"""English / Arabic. The app is written in English; when the user picks Arabic the
rendered HTML is translated on the way out (text, placeholders, titles), so the
templates stay clean and a missing string just falls back to English."""
import html
import re

AR = {
 "A delay on any of these moves the finish date.": "أي تأخير في هذه المهام يؤخر تاريخ الانتهاء.",
 "Accept": "قبول", "Add a task": "إضافة مهمة", "Add a teammate": "إضافة عضو للفريق",
 "Add dependency": "إضافة اعتمادية", "Add task": "إضافة المهمة", "Add to project": "إضافة للمشروع",
 "Add what needs doing, say what has to finish first, and Tempo works out the rest.": "أضف المطلوب، وحدّد ما يجب أن ينتهي أولاً، وTempo يحسب الباقي.",
 "All": "الكل", "All projects": "كل المشاريع", "All tasks": "كل المهام", "Already registered?": "عندك حساب؟",
 "Another task (optional)": "مهمة أخرى (اختياري)", "Assigned to": "مُسندة إلى", "Assignee": "المسؤول",
 "Assignments and dates": "التكليفات والتواريخ", "At least 6 characters.": "6 أحرف على الأقل.",
 "Best case": "أفضل حالة", "Blocked": "معطّلة", "Cancel": "إلغاء", "Cancelled": "ملغاة",
 "Chance of finishing on time": "فرصة الانتهاء في الموعد", "Change anything about this task.": "عدّل أي شيء في هذه المهمة.",
 "Choose a task": "اختر مهمة", "Completed": "مكتملة", "Create account": "إنشاء حساب", "Create an account": "إنشاء حساب",
 "Create project": "إنشاء المشروع", "Create your account": "أنشئ حسابك", "Critical": "حرجة", "Critical path": "المسار الحرج",
 "Critical path method table": "جدول طريقة المسار الحرج", "Critical tasks": "المهام الحرجة", "Current forecast": "التوقع الحالي",
 "Days": "الأيام", "Days off": "أيام الإجازة", "Deadline": "الموعد النهائي", "Delete": "حذف", "Dependencies": "الاعتماديات",
 "Dependency graph": "مخطط الاعتماديات", "Description (optional)": "الوصف (اختياري)", "Dismiss": "تجاهل", "Done": "المنجز",
 "Download CSV": "تنزيل CSV", "Edit": "تعديل", "Email": "البريد الإلكتروني", "Even odds (P50)": "فرصة متساوية (P50)",
 "ES/EF: earliest start/finish. LS/LF: latest start/finish without delaying the project. Slack = LS - ES.": "ES/EF: أبكر بداية/نهاية. LS/LF: أقصى بداية/نهاية دون تأخير المشروع. الفُسحة = LS - ES.",
 "Expected days": "الأيام المتوقعة", "Extra days": "أيام إضافية", "Fill in when the task is taking longer (or shorter) than expected.": "املأه عندما تستغرق المهمة وقتاً أطول (أو أقصر) من المتوقع.",
 "Finish": "النهاية", "Forecast": "التوقع", "Forecast duration": "المدة المتوقعة", "Forecast finish": "الانتهاء المتوقع",
 "Friday and Saturday": "الجمعة والسبت", "Saturday and Sunday": "السبت والأحد", "Has room to slide": "لها هامش للتأجيل",
 "High": "عالية", "Medium": "متوسطة", "Low": "منخفضة", "In Progress": "قيد التنفيذ", "To Do": "للتنفيذ",
 "Leave best and worst case empty and Tempo assumes 20% faster to 50% slower.": "اترك أفضل وأسوأ حالة فارغتين وسيفترض Tempo من 20% أسرع إلى 50% أبطأ.",
 "Likely range": "النطاق المرجح", "Limit (days)": "الحد (أيام)", "Main": "الرئيسي", "Manager": "مدير", "Name": "الاسم",
 "Near-critical": "شبه حرجة", "Near-critical (slack 1 to 2 days)": "شبه حرجة (فُسحة 1 إلى 2 يوم)", "New here?": "جديد هنا؟",
 "New project": "مشروع جديد", "Nothing": "لا شيء", "One account works across all your team's projects.": "حساب واحد يعمل في كل مشاريع فريقك.",
 "Original plan": "الخطة الأصلية", "Overloaded members": "أعضاء فوق طاقتهم", "Overview": "نظرة عامة", "Password": "كلمة المرور",
 "Pick a project, or start a new one.": "اختر مشروعاً أو ابدأ مشروعاً جديداً.", "Plan with no surprises": "خطة بلا مفاجآت",
 "Print or save as PDF": "طباعة أو حفظ PDF", "Priority": "الأولوية", "Progress": "التقدم", "Progress (%)": "التقدم (%)",
 "Project name": "اسم المشروع", "Projects": "المشاريع", "Rebalance the workload": "إعادة توزيع الحمل",
 "Red bars finish after the deadline": "الأشرطة الحمراء تنتهي بعد الموعد النهائي",
 "Red tasks decide the finish date. Amber tasks are one small delay away from joining them.": "المهام الحمراء تحدد تاريخ الانتهاء. والكهرمانية على بُعد تأخير صغير من الانضمام إليها.",
 "Remaining work": "العمل المتبقي", "Remove": "إزالة", "Report": "التقرير", "Revised days": "الأيام المعدّلة",
 "Revised duration": "المدة المعدّلة", "Risk": "المخاطرة", "Role": "الدور", "Run what-if": "تشغيل المحاكاة",
 "Safe bet (P80)": "رهان آمن (P80)", "Very safe (P90)": "آمن جداً (P90)", "Save": "حفظ", "Save changes": "حفظ التعديلات",
 "Schedule": "الجدول", "Search title or assignee": "ابحث بالعنوان أو المسؤول", "See suggested reassignments": "عرض اقتراحات إعادة التوزيع",
 "See which delay will hurt your deadline before it happens.": "اعرف أي تأخير سيضر بموعدك النهائي قبل أن يحدث.",
 "Share of simulated runs where the task sat on the longest chain. Watch these first.": "نسبة مرات المحاكاة التي كانت فيها المهمة على أطول سلسلة. راقبها أولاً.",
 "Show status": "عرض الحالة", "Sign in": "تسجيل الدخول", "Sign out": "تسجيل الخروج", "Skip to content": "تخطَّ إلى المحتوى",
 "Slack": "الفُسحة", "Slack: how far it can slide": "الفُسحة: مقدار التأجيل الممكن", "Spread of simulated finish days": "توزيع أيام الانتهاء المحاكاة",
 "Start": "البداية", "Start date": "تاريخ البداية", "Starts": "تبدأ", "Status": "الحالة", "Task": "المهمة",
 "Task days skip these when dates are calculated.": "أيام العمل تتخطى هذه الأيام عند حساب التواريخ.", "Tasks": "المهام",
 "Tasks and dependencies": "المهام والاعتماديات", "Tasks completed": "المهام المكتملة",
 "Tasks most likely to cause trouble": "المهام الأكثر احتمالاً للتسبب بمشاكل", "Tasks that most often decide the finish": "المهام التي تحدد الانتهاء غالباً",
 "Team": "الفريق", "Team member": "عضو الفريق",
 "Test delays without touching your plan, see your odds of finishing on time, and balance the workload.": "جرّب التأخيرات دون المساس بخطتك، واعرف فرصك في الانتهاء بالموعد، ووازن الحمل.",
 "The workload limit is how many days of remaining work a person can carry at once on this project.": "حد الحمل هو عدد أيام العمل المتبقية التي يمكن للشخص حملها في وقت واحد في هذا المشروع.",
 "Their account email": "بريد حسابه", "They need to register first, then you can add them here.": "يجب أن يسجّل أولاً، ثم تستطيع إضافته هنا.",
 "This task": "هذه المهمة", "Timeline": "الجدول الزمني", "Title": "العنوان", "Unassigned": "غير مسندة", "Waits for": "تنتظر",
 "What if a task slips?": "ماذا لو تأخرت مهمة؟", "What-if and risk": "ماذا لو والمخاطر", "With the delay": "مع التأخير",
 "Work every day": "العمل كل يوم", "Workload": "حمل العمل", "Workload bottlenecks": "اختناقات الحمل",
 "Workload limit (days)": "حد الحمل (أيام)", "Worst case": "أسوأ حالة", "Your projects": "مشاريعك", "Your role": "دورك",
 "Your saved plan has not changed.": "خطتك المحفوظة لم تتغير.", "can only start after": "لا تبدأ إلا بعد", "waits for": "تنتظر",
 "Deadline at risk: less than even odds of finishing on time": "الموعد النهائي في خطر: فرصة الانتهاء أقل من النصف",
 "On plan, but the deadline is tight": "على الخطة، لكن الموعد النهائي ضيق", "On track": "على المسار الصحيح",
 "Set a project deadline to see your on-time chance.": "حدّد موعداً نهائياً للمشروع لترى فرصتك في الانتهاء بالوقت.",
 # messages
 "Account created. Sign in to continue.": "تم إنشاء الحساب. سجّل الدخول للمتابعة.", "Email or password is incorrect.": "البريد أو كلمة المرور غير صحيحة.",
 "Project created. Add your first tasks.": "تم إنشاء المشروع. أضف أولى مهامك.", "Task added.": "تمت إضافة المهمة.", "Task updated.": "تم تحديث المهمة.",
 "Pick both tasks.": "اختر المهمتين.", "Both tasks must belong to this project.": "يجب أن تنتمي المهمتان لهذا المشروع.",
 "A task can't depend on itself.": "لا يمكن لمهمة أن تعتمد على نفسها.", "That dependency already exists.": "هذه الاعتمادية موجودة بالفعل.",
 "Dependency removed.": "تمت إزالة الاعتمادية.", "Workload limit must be a whole number of days, 1 or more.": "يجب أن يكون حد الحمل عدداً صحيحاً من الأيام، 1 أو أكثر.",
 "No Tempo account uses that email. Ask them to register first.": "لا يوجد حساب Tempo بهذا البريد. اطلب منه التسجيل أولاً.",
 "Workload limit updated.": "تم تحديث حد الحمل.", "Suggestion dismissed. Assignments are unchanged.": "تم تجاهل الاقتراح. التكليفات كما هي.",
 "Task reassigned.": "تمت إعادة إسناد المهمة.", "Enter the dates in a valid format.": "أدخل التواريخ بصيغة صحيحة.",
 "Give the project a name.": "أعطِ المشروع اسماً.", "Pick one of the weekend options.": "اختر أحد خيارات العطلة.",
 "The deadline can't be before the start date.": "لا يمكن أن يسبق الموعد النهائي تاريخ البداية.",
 "Duration must be a whole number of days, 1 or more.": "يجب أن تكون المدة عدداً صحيحاً من الأيام، 1 أو أكثر.",
 "Best case must be a whole number of days, 1 or more.": "يجب أن تكون أفضل حالة عدداً صحيحاً من الأيام، 1 أو أكثر.",
 "Worst case must be a whole number of days, 1 or more.": "يجب أن تكون أسوأ حالة عدداً صحيحاً من الأيام، 1 أو أكثر.",
 "Progress must be a number from 0 to 100.": "يجب أن يكون التقدم رقماً من 0 إلى 100.",
 "Revised duration must be a whole number of days, 1 or more.": "يجب أن تكون المدة المعدّلة عدداً صحيحاً من الأيام، 1 أو أكثر.",
 "Delay must be a whole number of days, 0 or more.": "يجب أن يكون التأخير عدداً صحيحاً من الأيام، 0 أو أكثر.",
 "Pick a task and enter its delay in days.": "اختر مهمة وأدخل تأخيرها بالأيام.", "Enter your name.": "أدخل اسمك.",
 "Enter a valid email address.": "أدخل بريداً إلكترونياً صحيحاً.", "Use a password with at least 6 characters.": "استخدم كلمة مرور من 6 أحرف على الأقل.",
 "That email is already registered. Sign in instead.": "هذا البريد مسجّل بالفعل. سجّل الدخول بدلاً من ذلك.",
 # my tasks
 "Board": "اللوحة", "Drag cards between columns to update status.": "اسحب البطاقات بين الأعمدة لتحديث الحالة.", "Only my tasks": "مهامي فقط",
 "Saved": "تم الحفظ", "You can only move your own tasks.": "تستطيع نقل مهامك فقط.", "Could not save. Try again.": "تعذّر الحفظ. حاول مجدداً.", "Move to": "انقل إلى",
 "My tasks": "مهامي", "Everything assigned to you across all projects, in the order it needs attention.": "كل ما أُسند إليك عبر جميع المشاريع، مرتباً حسب الأهمية.",
 "Overdue": "متأخرة", "Due today": "مستحقة اليوم", "This week": "هذا الأسبوع", "Later": "لاحقاً", "Mark done": "تم",
 "Start now": "ابدأ الآن", "+25% progress": "+25% تقدم", "Nothing assigned to you yet. When a manager gives you tasks they show up here.": "لم يُسند إليك شيء بعد. عندما يكلّفك المدير بمهام ستظهر هنا.",
 "Marked as done.": "تم إنجاز المهمة.", "Task started.": "بدأت المهمة.", "Progress updated.": "تم تحديث التقدم.",
 "A delay here moves the deadline": "أي تأخير هنا يؤخر الموعد النهائي", "Open project": "فتح المشروع",
 "Not set": "غير محدد", "Edit task": "تعديل المهمة", "Peak load": "أقصى حمل",
 "No one is over their workload limit, so there is nothing to rebalance.": "لا أحد فوق حد حمله، فلا شيء لإعادة توزيعه.",
 "No one is over their workload limit.": "لا أحد فوق حد حمله.",
 "No task can move without putting the finish date at risk. Consider raising a limit or cutting scope.": "لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق.",
 "Cancelled tasks can't be part of a dependency.": "لا يمكن ربط الاعتمادية بمهمة ملغاة.",
 "(no longer applies: the task is cancelled)": "(لا تنطبق الآن: المهمة ملغاة)",
}
PATTERNS = [(re.compile(p, re.S), r) for p, r in [
 (r"(Sign in|Create account|Projects|My tasks) - Tempo", "{t0} - Tempo"),
 (r"(Tasks|Board|Team|Schedule|Report|What-if and risk|Edit task) - (.+)", "{t0} - {1}"),
 (r"Status report: (.+)", "تقرير الحالة: {0}"),
 (r"Slipping: (\d+) working day\(s\) behind the original plan", "متأخر: {0} يوم عمل عن الخطة الأصلية"),
 (r"Deadline at risk: the forecast lands (\d+) working day\(s\) late", "الموعد النهائي في خطر: التوقع يتأخر {0} يوم عمل"),
 (r"Taking longer than planned: (.+?)\. (\d+)% chance of finishing by the deadline\.", "تستغرق وقتاً أطول من المخطط: {0}. فرصة الانتهاء قبل الموعد {1}%."),
 (r"Taking longer than planned: (.+)\.", "تستغرق وقتاً أطول من المخطط: {0}."),
 (r"(\d+)% chance of finishing by the deadline\.", "فرصة الانتهاء قبل الموعد النهائي {0}%."),
 (r"The project finishes (\d+) working day\(s\) later\.", "ينتهي المشروع بعد {0} يوم عمل إضافية."),
 (r"Overall progress: (\d+)%", "التقدم الكلي: {0}%"),
 (r"Workload limit for (.+)", "حد الحمل لـ {0}"),
 (r"([\d.]+)d remaining of (\d+)d limit", "متبقي {0} يوم من حد {1} يوم"),
 (r"(\d+)% of runs", "{0}% من المحاولات"),
 (r"Day (\d+): (\d+) runs", "اليوم {0}: {1} محاولة"),
 (r"Day (\d+)( \(\+\d+\))?", "اليوم {0}{1}"),
 (r"now (\d+)", "الآن {0}"),
 (r"of (\d+) simulated runs finished by (.+)\.", "من {0} محاولة محاكاة انتهت بحلول {1}."),
 (r"(.+) has ([\d.]+) days of remaining work against a limit of (\d+) \(([\d.]+) over\)\.", "{0} لديه {1} يوم من العمل المتبقي مقابل حد {2} (زيادة {3})."),
 (r"(.+) goes from ([\d.]+)d to ([\d.]+)d \(limit (\d+)d\); (.+) goes from ([\d.]+)d to ([\d.]+)d\. The task has (\d+)d of slack\.", "{0} ينتقل من {1} إلى {2} يوم (الحد {3})؛ و{4} من {5} إلى {6} يوم. فُسحة المهمة {7} يوم."),
 (r"Move \"(.+)\" from (.+) to (.+)", "انقل \"{0}\" من {1} إلى {2}"),
 (r"(.+): (\d+ \w{3}) to (\d+ \w{3}) \((\d+) days?\), (.+)", "{0}: من {1} إلى {2} ({3} أيام)، {4}"),
 (r"(\d+ \w{3}) to (\d+ \w{3}) · (\d+)d", "{0} إلى {1} · {2} يوم"),
 (r"Generated (.+)\. Use your browser's print dialog to save as PDF\.", "تم الإنشاء {0}. استخدم نافذة الطباعة في المتصفح للحفظ كـ PDF."),
 (r"Deleted \"(.+)\" and its dependency links\.", "تم حذف \"{0}\" وروابط اعتمادياتها."),
 (r"\"(.+)\" now waits for \"(.+)\"\.", "\"{0}\" الآن تنتظر \"{1}\"."),
 (r"(.+) is already on this project\.", "{0} موجود بالفعل في هذا المشروع."),
 (r"(.+) joined the project\.", "انضم {0} إلى المشروع."),
 (r"Circular dependency: (.+)", "اعتمادية دائرية: {0}"),
 (r"(High|Medium|Low) (\d+)", "{t0} {1}"),
 (r"([\d.]+)d at once · (\d+)d limit", "{0} يوم في وقت واحد · حد {1} يوم"),
 (r"(\d+) days", "{0} يوم"),
 (r"(.+) is over the limit\. No task can move without putting the finish date at risk\. Consider raising a limit or cutting scope\.",
  "{0} فوق حد الحمل. لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق."),
 (r"(.+) are over the limit\. No task can move without putting the finish date at risk\. Consider raising a limit or cutting scope\.",
  "{0} فوق حد الحمل. لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق."),
]]
DAYS = {"Mon": "الإثنين", "Tue": "الثلاثاء", "Wed": "الأربعاء", "Thu": "الخميس", "Fri": "الجمعة", "Sat": "السبت", "Sun": "الأحد"}
MONTHS = {"Jan": "يناير", "Feb": "فبراير", "Mar": "مارس", "Apr": "أبريل", "May": "مايو", "Jun": "يونيو",
          "Jul": "يوليو", "Aug": "أغسطس", "Sep": "سبتمبر", "Oct": "أكتوبر", "Nov": "نوفمبر", "Dec": "ديسمبر"}
_DAY = re.compile(r"\b(%s)\b(?= \d)" % "|".join(DAYS))
_MON = re.compile(r"(?<=\d )(%s)\b" % "|".join(MONTHS))


def _dates(s):
    return _MON.sub(lambda m: MONTHS[m.group(1)], _DAY.sub(lambda m: DAYS[m.group(1)], s))


def tr(s):
    r = AR.get(s)
    if r is None:
        r = s
        for rx, rep in PATTERNS:
            m = rx.fullmatch(s)
            if m:
                g = [x or "" for x in m.groups()]
                r = rep.format(*g, **{"t%d" % i: tr(x) for i, x in enumerate(g)})
                break
    return _dates(r)


# Templates mark user data with these two characters (the |raw filter), so a task
# called "Save" is never rewritten into Arabic on its way to the page.
RAW_OPEN = "\ue000"
RAW_CLOSE = "\ue001"

_SPLIT = re.compile(r"(<(?:script|style)\b.*?</(?:script|style)>)", re.S | re.I)
_TEXT = re.compile(r">([^<>]+)<")
_ATTR = re.compile(r'\b(placeholder|title|aria-label|alt|data-l)="([^"]+)"')
_OPT = re.compile(r"<option(?![^>]*\bvalue=)([^>]*)>([^<]*)</option>")


def _text(m):
    raw = m.group(1)
    if RAW_OPEN in raw or RAW_CLOSE in raw:      # user data: leave it exactly as it is
        return ">" + raw.replace(RAW_OPEN, "").replace(RAW_CLOSE, "") + "<"
    core = " ".join(html.unescape(raw).split())
    out = tr(core) if core else core
    if not core or out == core:
        return m.group(0)
    lead = raw[:len(raw) - len(raw.lstrip())]
    trail = raw[len(raw.rstrip()):]
    return ">" + lead + html.escape(out, quote=False) + trail + "<"


def _attr(m):
    if RAW_OPEN in m.group(2) or RAW_CLOSE in m.group(2):
        return '%s="%s"' % (m.group(1), m.group(2).replace(RAW_OPEN, "").replace(RAW_CLOSE, ""))
    core = " ".join(html.unescape(m.group(2)).split())
    return '%s="%s"' % (m.group(1), html.escape(tr(core), quote=True))


def translate_html(page):
    parts = _SPLIT.split(page)
    for i in range(0, len(parts), 2):   # odd parts are <script>/<style>: left alone
        c = _OPT.sub(lambda m: '<option value="%s"%s>%s</option>' % (m.group(2).strip(), m.group(1), m.group(2)), parts[i])
        c = _ATTR.sub(_attr, c)
        parts[i] = _TEXT.sub(_text, c)
    return "".join(parts)
