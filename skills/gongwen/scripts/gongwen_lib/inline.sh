escape_string() {
  local s="$1"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  printf '%s' "$s"
}

escape_content() {
  local s="$1"
  s="${s//\\/\\\\}"
  s="${s//\[/\\[}"
  s="${s//\]/\\]}"
  s="${s//#/\\#}"
  s="${s//\$/\\$}"
  s="${s//%/\\%}"
  s="${s//&/\\&}"
  printf '%s' "$s"
}

convert_punctuation() {
  local s="$1"
  s="${s//,/，}"
  s="${s//;/；}"
  s="${s//\?/？}"
  s="${s//\(/（}"
  s="${s//\)/）}"
  s="${s//:/：}"
  printf '%s' "$s"
}

render_plain_segment() {
  local s="$1" part
  while [[ "$s" == *"<br>"* ]]; do
    part="${s%%<br>*}"
    escape_content "$(convert_punctuation "$part")"
    printf '#linebreak()'
    s="${s#*<br>}"
  done
  escape_content "$(convert_punctuation "$s")"
}

render_link_segment() {
  local text="$1" match label target before
  local pattern='\[([^][[:cntrl:]]+)\]\((<(https?://[^<>[:space:][:cntrl:]]+)>|(https?://[^()<>[:space:][:cntrl:]]+))\)'
  while [[ "$text" =~ $pattern ]]; do
    match="${BASH_REMATCH[0]}"
    label="${BASH_REMATCH[1]}"
    target="${BASH_REMATCH[3]:-${BASH_REMATCH[4]}}"
    before="${text%%"$match"*}"
    render_plain_segment "$before"
    printf '#link("%s")[#underline[' "$(escape_string "$target")"
    render_plain_segment "$label"
    printf ']]'
    text="${text#*"$match"}"
  done
  render_plain_segment "$text"
}

render_inline() {
  local s="$1" before strong
  while [[ "$s" == *"**"* ]]; do
    before="${s%%\*\**}"
    s="${s#*\*\*}"
    if [[ "$s" != *"**"* ]]; then
      render_link_segment "$before"
      printf '**'
      render_link_segment "$s"
      return
    fi
    strong="${s%%\*\**}"
    s="${s#*\*\*}"
    render_link_segment "$before"
    printf '#strong['
    render_link_segment "$strong"
    printf ']'
  done
  render_link_segment "$s"
}
