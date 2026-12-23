import argparse
import json
import os
import re
import subprocess
import tempfile
import shutil
from pathlib import Path


FACTS = {'course_name', 'course_attribute', 'textbook_name', 'class_name', 'teachers', 'first_teaching_day', 'course_total_hours'}
FIELDS = {'title', 'cover', 'analysis_title', 'goals', 'topics', 'focus', 'difficulty', 'period_title', 'intro', 'rows'}
METHODS = {'讲授法', '问答法', '讨论法', '演示法', '实验实习法', '参观法', '自学指导法', '练习法'}
HOMEWORK = {'作业', '课后作业'}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def parse_facts(lines):
    check(next(lines, '') == '---', '源稿须以 YAML 课程事实开头')
    facts = {}
    for line in lines:
        if line == '---':
            break
        key, separator, value = line.partition(':')
        check(separator and key in FACTS and key not in facts, f'未知或重复的课程事实：{key}')
        facts[key] = json.loads(value.strip())
        check(isinstance(facts[key], str) and facts[key].strip(), f'{key} 须为非空双引号字符串')
    else:
        raise ValueError('缺少 YAML 结束分隔符')
    check(FACTS - {'first_teaching_day', 'course_attribute', 'course_total_hours'} <= facts.keys(), '缺少必填课程事实')
    return facts


def parse_markdown(source, first_period):
    check(source.suffix.lower() == '.md', '只接受 Markdown 源稿')
    lines = iter(line.strip() for line in source.read_text(encoding='utf-8-sig').splitlines() if line.strip())

    def take(prefix):
        line = next(lines, '')
        check(line.startswith(prefix) and line[len(prefix):].strip(), f'缺少「{prefix}」或顺序有误')
        return line[len(prefix):].strip()

    facts = parse_facts(lines)
    analysis_title = take('## ')
    check(re.fullmatch(r'学习单元\s+.+\s+内容分析', analysis_title), '学习单元内容分析标题有误')
    sections = {}
    current = next(lines, '')
    for key, heading in zip(('goals', 'topics', 'focus', 'difficulty'), ('教学目标', '教学内容', '重点', '难点')):
        check(current == f'### {heading}', f'缺少「{heading}」或顺序有误')
        items = []
        while item := re.fullmatch(r'(?:-|[1-9]\d*\.)\s+(.+)', current := next(lines, '')):
            items.append(item[1].strip())
        sections[key] = items
    unit = current[3:].split('|') if current.startswith('## ') else []
    check(len(unit) == 2, '学习单元标题须为「## 学习单元|学习内容」')
    intro = ['学习单元', unit[0].strip(), '学习内容', unit[1].strip()]

    rows = []
    current = next(lines, '')
    while current:
        if current == '---':
            rows.append(['课间', '', '', ''])
            current = next(lines, '')
            continue
        check(current.startswith('### '), f'应为活动标题或课间分隔线：{current}')
        heading = [part.strip() for part in current[4:].split('|')]
        check(len(heading) <= 3 and all(heading), '活动标题格式为「活动|方法|分钟」，末尾项可省略')
        activity, method, minutes = (heading + [''] * 3)[:3]
        methods = re.split(r'\s*[、；;]\s*', method) if method else []
        check(len(set(methods)) == len(methods) and set(methods) <= METHODS, '方法栏须使用规范教学方法，不写具体课堂动作')
        check(activity != '课间', '课间使用独立的 --- 分隔线')
        details = []
        while (current := next(lines, '')) and not current.startswith('#') and current != '---':
            details.append(current)
        design = '\n'.join(details)
        rows.append([activity, design, '\n'.join(methods), minutes])
    periods = 1 + sum(row[0] == '课间' for row in rows)
    check(first_period >= 1, '起始课时必须为正整数')
    period_title = f'第{first_period}课时' if periods == 1 else f'第{first_period}至第{first_period + 1}课时'
    facts.setdefault('course_attribute', '理论课程')
    cover = [facts[key] for key in ('course_name', 'course_attribute', 'textbook_name', 'class_name')]
    cover += [facts.get('course_total_hours', '待定'), facts['teachers'], facts.get('first_teaching_day', '待定')]
    return dict(title='教学设计方案（一）', cover=cover, analysis_title=analysis_title, period_title=period_title,
                intro=intro, rows=rows, **sections)


def validate(plan):
    def filled(value):
        return isinstance(value, str) and all(line.strip() for line in value.split('\n'))

    check(isinstance(plan, dict) and set(plan) == FIELDS, '栏目缺失或有新增栏目')
    for key in ('title', 'analysis_title', 'period_title'):
        check(filled(plan[key]), f'{key} 不可留空')
    for key in ('cover', 'goals', 'topics', 'focus', 'difficulty', 'intro'):
        check(isinstance(plan[key], list) and plan[key] and all(map(filled, plan[key])), f'{key} 不可有空段')
    check(len(plan['cover']) == 7 and len(plan['intro']) == 4, '封面或表首字段数有误')
    for section, labels in (('focus', ('重点', '依据', '突出方法')), ('difficulty', ('难点', '依据', '突破方法'))):
        items = plan[section]
        check(len(items) == 3 and all(item.startswith(label + '：') and item[len(label) + 1:].strip()
                                      for label, item in zip(labels, items)), '重难点须分别写成三行：内容、依据、方法')
    check(plan['intro'][::2] == ['学习单元', '学习内容'], '表首字段与模板不符')
    title = re.fullmatch(r'第([1-9]\d*)(?:至第([1-9]\d*))?课时', plan['period_title'])
    check(title, '课时标题格式错误')
    first, last = title.groups()
    check(not last or int(last) == int(first) + 1, '双课时须连续')
    check(isinstance(plan['rows'], list), '需要活动行列表')
    periods = [[]]
    after = False
    for row in plan['rows']:
        check(isinstance(row, list) and len(row) == 4, '活动行必须为四列')
        activity, design, method, minutes = row
        check(filled(activity) and (activity == '课间' or filled(design)) and (method == '' or filled(method)), '活动内容缺失或有空段')
        if activity == '课间':
            check(len(periods) == 1 and row == ['课间', '', '', ''], '课间行格式或位置有误')
            periods.append([])
            after = False
        elif not minutes:
            check(minutes == '' and ((activity == '课前任务' and len(periods) == 1 and not periods[0])
                  or (activity in HOMEWORK and periods[-1] and not after)), '非计时活动只能位于课前或课后')
            after = activity in HOMEWORK
        else:
            check(isinstance(minutes, str) and minutes in {'5', '10', '15', '20', '25'}
                  and method and not after and activity not in HOMEWORK,
                  '计时活动须有方法、用时为 5–25 分钟的 5 分钟倍数，且不得排在作业后')
            if int(minutes) >= 20:
                check(len(re.findall(r'(?m)^(?:教师活动|学生活动|评价与反馈)：', design)) >= 4
                      and all(label in design for label in ('教师活动：', '学生活动：', '评价与反馈：')),
                      '20–25分钟的合并环节须写出多个课堂动作、学生任务和评价反馈')
            check('导入' not in activity or (not periods[-1] and int(minutes) <= 5), '导入须在该节起始且最多 5 分钟')
            periods[-1].append(int(minutes))
    check(len(periods) == (2 if last else 1) and all(sum(part) == 45 for part in periods), '每节必须独立合计 45 分钟')
    return periods


def render_typst(plan, output):
    payload = json.dumps(plan, ensure_ascii=False, indent=2)
    template = Path(__file__).resolve().parents[1] / 'templates' / 'lesson.typ'
    with output.open('x', encoding='utf-8') as handle:
        handle.write(template.read_text(encoding='utf-8') + '\n#render(json(bytes(' + json.dumps(payload, ensure_ascii=False) + ')))\n')


def plan_model(source, plan, settings):
    course, _, _, class_name, _, teacher, _ = plan['cover']
    groups = [[]]
    for activity, design, _, minutes in plan['rows']:
        if activity == '课间':
            groups.append([])
        elif minutes:
            groups[-1].append(re.split(r'；学生活动：|\n学生活动：', design)[0].removeprefix('教师活动：').replace('\n', '；'))
    stages = []
    for offset, topics in enumerate(groups):
        consumption = [{'term_week': settings.term_week, 'weekday_number': settings.weekday}]
        stages.append({'title': f'第{settings.first_period + offset}课时', 'rows': [dict(
            title='；'.join(topics), hours=1, term_week=settings.term_week, weekday=settings.weekday,
            hour_consumption=consumption)]})
    return dict(source_markdown=str(source), metadata=dict(course_name=course, major_name=settings.major,
                teacher_name=teacher, class_name=class_name), derived=dict(term_label=settings.school_year + settings.semester),
                scheduling=dict(course=dict(school_year=settings.school_year, semester=settings.semester,
                                            term_week=settings.term_week), row_consumption_summary=[]),
                schedule=dict(tasks=[dict(title=plan['intro'][1] + '：' + plan['intro'][3], total_hours=len(stages), stages=stages)]))


def publish(source, output, plan, typst, publisher, settings):
    check(output.is_dir() and not output.is_symlink(), '交付根须为已存在的专用目录')
    prefix = plan['cover'][0]
    check(re.fullmatch(r'[\w（）() -]+', prefix), '课程名称不能安全用作发布文件名')
    markdown = prefix + '教学资料.md'
    package = prefix + '教学资料.pdf'
    module = prefix + '教学设计方案.pdf'
    plan_pdf = prefix + '授课进度计划表.pdf'
    plan_docx = prefix + '授课进度计划表.docx'
    delivery = dict(filename_prefix=prefix, expected_public_filenames=[markdown, package, plan_pdf, plan_docx, module],
                    public_markdown_filename=markdown, public_package_pdf_filename=package,
                    public_plan_docx_filename=plan_docx,
                    module_pdfs=[dict(public_pdf_suffix='授课进度计划表', public_pdf_filename=plan_pdf),
                                 dict(public_pdf_suffix='教学设计方案', public_pdf_filename=module)])
    work = output / '.work'
    check(not work.is_symlink(), '禁止使用符号链接工作目录')
    work.mkdir(exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix='theory-', dir=work))
    try:
        candidate, evidence = stage / 'candidate', stage / 'evidence'
        candidate.mkdir()
        evidence.mkdir()
        draft = evidence / '教学设计方案.typ'
        render_typst(plan, draft)
        subprocess.run([typst, 'compile', str(draft), str(candidate / module)], check=True)
        shutil.copyfile(source, candidate / markdown)
        model = evidence / 'model.json'
        shared_model = plan_model(source, plan, settings)
        shared_model['public_delivery'] = delivery
        model.write_text(json.dumps(shared_model, ensure_ascii=False), encoding='utf-8')
        plan_typ = evidence / '授课进度计划表.typ'
        subprocess.run(['node', str(publisher.with_name('teaching-plan-renderer.js')), str(model), str(plan_typ)], check=True)
        subprocess.run([typst, 'compile', '--creation-timestamp', '0', str(plan_typ), str(candidate / plan_pdf)], check=True)
        subprocess.run(['python3', str(publisher.with_name('teaching-plan-docx-renderer.py')), str(model),
                        str(publisher.parent.parent / 'templates' / 'teaching-plan-template.docx'), str(candidate / plan_docx)], check=True)
        from pypdf import PdfWriter
        with PdfWriter() as merged:
            merged.append(candidate / plan_pdf)
            merged.append(candidate / module)
            merged.write(candidate / package)
        subprocess.run(['node', str(publisher), 'publish', str(output), stage.name, str(candidate), str(model)], check=True)
    finally:
        subprocess.run(['node', str(publisher), 'cleanup', str(output), stage.name], check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['render-typst', 'render-package'])
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--typst', default='typst')
    parser.add_argument('--first-period', type=int, required=True)
    parser.add_argument('--major', default='待定')
    parser.add_argument('--school-year', default='')
    parser.add_argument('--semester', default='')
    parser.add_argument('--term-week', default='待定')
    parser.add_argument('--weekday', default='待定')
    skill_root = Path(__file__).resolve().parents[2]
    publisher_script = Path('teaching-design-package/scripts/delivery-transaction.js')
    candidates = [skill_root / publisher_script, skill_root / 'presto' / publisher_script]
    hermes_home = os.environ.get('HERMES_HOME')
    if hermes_home:
        candidates.append(Path(hermes_home) / 'skills' / 'presto' / publisher_script)
    default_publisher = next((path for path in candidates if path.is_file()), candidates[0])
    parser.add_argument('--publisher', type=Path, default=default_publisher)
    args = parser.parse_args()
    try:
        plan = parse_markdown(args.source, args.first_period)
        periods = validate(plan)
        if args.mode == 'render-typst':
            check(args.output.suffix == '.typ', '诊断产物需使用 .typ 扩展名')
            render_typst(plan, args.output)
        else:
            check(args.publisher.is_file(), '缺少教学设计系列共用发布器')
            publish(args.source, args.output, plan, args.typst, args.publisher, args)
        print('课时分段：', periods)
    except (ValueError, OSError, IndexError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
