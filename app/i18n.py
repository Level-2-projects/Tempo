"""English / Arabic.

The app is written in English. A string becomes Arabic in one of two ways:

* ``translate_html`` rewrites the rendered page on the way out (text, titles,
  placeholders, aria-labels), so the templates stay in a single language and a
  string that is missing from the dictionary simply stays English;
* ``t()`` translates a sentence the Python code composes itself - a flash
  message, the CSV export, an error page - where the data sits inside the
  sentence and the word order has to change with it.

``fmt_date`` / ``fmt_short`` / ``fmt_datetime`` print dates the way each
language writes them, and the numbers stay in Latin digits in both languages so
a percentage or a day count never looks different from the number next to it.
"""

import html
import re
from datetime import date, datetime

DEFAULT_LANG = "en"
LANGS = ("en", "ar")

AR = {
    # ---------------------------------------------------------------- shell ----
    "A delay on any of these moves the finish date.": "أي تأخير في هذه المهام يؤخر تاريخ الانتهاء.",
    "Accept": "قبول",
    "Add a task": "إضافة مهمة",
    "Add a teammate": "إضافة عضو للفريق",
    "Add dependency": "إضافة اعتمادية",
    "Add task": "إضافة المهمة",
    "Add to project": "إضافة للمشروع",
    "Add what needs doing, say what has to finish first, and Tempo works out the rest.": "أضف المطلوب، وحدّد ما يجب أن ينتهي أولاً، وTempo يحسب الباقي.",
    "All": "الكل",
    "All projects": "كل المشاريع",
    "All tasks": "كل المهام",
    "Already registered?": "عندك حساب؟",
    "Another task (optional)": "مهمة أخرى (اختياري)",
    "Assigned to": "مُسندة إلى",
    "Assignee": "المسؤول",
    "Assignments and dates": "التكليفات والتواريخ",
    "At least 6 characters.": "6 أحرف على الأقل.",
    "Best case": "أفضل حالة",
    "Blocked": "معطّلة",
    "Cancel": "إلغاء",
    "Chance of finishing on time": "فرصة الانتهاء في الموعد",
    "Change anything about this task.": "عدّل أي شيء في هذه المهمة.",
    "Choose a task": "اختر مهمة",
    "Completed": "مكتملة",
    "Create account": "إنشاء حساب",
    "Create an account": "إنشاء حساب",
    "Create project": "إنشاء المشروع",
    "Create your account": "أنشئ حسابك",
    "Critical": "حرجة",
    "Critical path": "المسار الحرج",
    "Critical path method table": "جدول طريقة المسار الحرج",
    "Critical tasks": "المهام الحرجة",
    "Current forecast": "التوقع الحالي",
    "Days": "الأيام",
    "Days off": "أيام الإجازة",
    "Deadline": "الموعد النهائي",
    "Delete": "حذف",
    "Dependencies": "الاعتماديات",
    "Dependency graph": "مخطط الاعتماديات",
    "Description (optional)": "الوصف (اختياري)",
    "Dismiss": "تجاهل",
    "Done": "المنجز",
    "Download CSV": "تنزيل CSV",
    "Edit": "تعديل",
    "Email": "البريد الإلكتروني",
    "Even odds (P50)": "فرصة متساوية (P50)",
    "ES/EF: earliest start/finish. LS/LF: latest start/finish without delaying the project. Slack = LS - ES.": "ES/EF: أبكر بداية/نهاية. LS/LF: أقصى بداية/نهاية دون تأخير المشروع. الفُسحة = LS - ES.",
    "Expected days": "الأيام المتوقعة",
    "Extra days": "أيام إضافية",
    "Fill in when the task is taking longer (or shorter) than expected.": "املأه عندما تستغرق المهمة وقتاً أطول (أو أقصر) من المتوقع.",
    "Finish": "النهاية",
    "Forecast": "التوقع",
    "Forecast duration": "المدة المتوقعة",
    "Forecast finish": "الانتهاء المتوقع",
    "Friday and Saturday": "الجمعة والسبت",
    "Saturday and Sunday": "السبت والأحد",
    "Has room to slide": "لها هامش للتأجيل",
    "High": "عالية",
    "Low": "منخفضة",
    "In Progress": "قيد التنفيذ",
    "To Do": "للتنفيذ",
    "Leave best and worst case empty and Tempo assumes 20% faster to 50% slower.": "اترك أفضل وأسوأ حالة فارغتين وسيفترض Tempo من 20% أسرع إلى 50% أبطأ.",
    "Likely range": "النطاق المرجح",
    "Limit (days)": "الحد (أيام)",
    "Main": "الرئيسي",
    "Manager": "مدير",
    "Name": "الاسم",
    "Near-critical": "شبه حرجة",
    "Near-critical (slack 1 to 2 days)": "شبه حرجة (فُسحة 1 إلى 2 يوم)",
    "New here?": "جديد هنا؟",
    "One delay moves the deadline": "تأخير واحد يحرّك الموعد النهائي.",
    "Tempo reads your tasks, dependencies and days off, then shows the one delay that actually moves the finish date.": "تيمبو يقرأ مهامك واعتمادياتك وأيام الإجازة، ويوريك التأخير اللي بيحرّك تاريخ الانتهاء فعلاً.",
    "Delay forecast": "توقع التأخير",
    "Every forecast is 1,000 simulated runs of your own plan, not a guess.": "كل توقع مبني على ألف محاكاة لخطتك نفسها، مش تخمين.",
    "Your plan, task by task, up to the deadline": "خطتك، مهمة ورا مهمة، لحد الموعد النهائي",
    "Running late": "متأخرة",
    "New project": "مشروع جديد",
    "Nothing": "لا شيء",
    "One account works across all your team's projects.": "حساب واحد يعمل في كل مشاريع فريقك.",
    "Original plan": "الخطة الأصلية",
    "Overloaded members": "أعضاء فوق طاقتهم",
    "Overview": "نظرة عامة",
    "Password": "كلمة المرور",
    "Pick a project, or start a new one.": "اختر مشروعاً أو ابدأ مشروعاً جديداً.",
    "Plan with no surprises": "خطة بلا مفاجآت",
    "Print or save as PDF": "طباعة أو حفظ PDF",
    "Priority": "الأولوية",
    "Progress": "التقدم",
    "Progress (%)": "التقدم (%)",
    "Project name": "اسم المشروع",
    "Projects": "المشاريع",
    "Rebalance the workload": "إعادة توزيع الحمل",
    "Red bars finish after the deadline": "الأشرطة الحمراء تنتهي بعد الموعد النهائي",
    "Red tasks decide the finish date. Amber tasks are one small delay away from joining them.": "المهام الحمراء تحدد تاريخ الانتهاء. والكهرمانية على بُعد تأخير صغير من الانضمام إليها.",
    "Remaining work": "العمل المتبقي",
    "Remove": "إزالة",
    "Report": "التقرير",
    "Revised days": "الأيام المعدّلة",
    "Revised duration": "المدة المعدّلة",
    "Risk": "المخاطرة",
    "Role": "الدور",
    "Run what-if": "تشغيل المحاكاة",
    "Safe bet (P80)": "رهان آمن (P80)",
    "Very safe (P90)": "آمن جداً (P90)",
    "Save": "حفظ",
    "Save changes": "حفظ التعديلات",
    "Schedule": "الجدول",
    "Search title or assignee": "ابحث بالعنوان أو المسؤول",
    "See suggested reassignments": "عرض اقتراحات إعادة التوزيع",
    "See which delay will hurt your deadline before it happens.": "اعرف أي تأخير سيضر بموعدك النهائي قبل أن يحدث.",
    "Share of simulated runs where the task sat on the longest chain. Watch these first.": "نسبة مرات المحاكاة التي كانت فيها المهمة على أطول سلسلة. راقبها أولاً.",
    "Show status": "عرض الحالة",
    "Sign in": "تسجيل الدخول",
    "Sign out": "تسجيل الخروج",
    "Skip to content": "تخطَّ إلى المحتوى",
    "Slack": "الفُسحة",
    "Slack: how far it can slide": "الفُسحة: مقدار التأجيل الممكن",
    "Spread of simulated finish days": "توزيع أيام الانتهاء المحاكاة",
    "Start": "البداية",
    "Start date": "تاريخ البداية",
    "Starts": "تبدأ",
    "Status": "الحالة",
    "Task": "المهمة",
    "Task days skip these when dates are calculated.": "أيام العمل تتخطى هذه الأيام عند حساب التواريخ.",
    "Tasks": "المهام",
    "Tasks and dependencies": "المهام والاعتماديات",
    "Tasks completed": "المهام المكتملة",
    "Tasks most likely to cause trouble": "المهام الأكثر احتمالاً للتسبب بمشاكل",
    "Tasks that most often decide the finish": "المهام التي تحدد الانتهاء غالباً",
    "Team": "الفريق",
    "Team member": "عضو الفريق",
    "Test delays without touching your plan, see your odds of finishing on time, and balance the workload.": "جرّب التأخيرات دون المساس بخطتك، واعرف فرصك في الانتهاء بالموعد، ووازن الحمل.",
    "The workload limit is how many days of remaining work a person can carry at once on this project.": "حد الحمل هو عدد أيام العمل المتبقية التي يمكن للشخص حملها في وقت واحد في هذا المشروع.",
    "Their account email": "بريد حسابه",
    "They need to register first, then you can add them here.": "يجب أن يسجّل أولاً، ثم تستطيع إضافته هنا.",
    "This task": "هذه المهمة",
    "Timeline": "الجدول الزمني",
    "Title": "العنوان",
    "Unassigned": "غير مسندة",
    "Waits for": "تنتظر",
    "What if a task slips?": "ماذا لو تأخرت مهمة؟",
    "What-if and risk": "ماذا لو والمخاطر",
    "With the delay": "مع التأخير",
    "Work every day": "العمل كل يوم",
    "Workload": "حمل العمل",
    "Workload bottlenecks": "اختناقات الحمل",
    "Workload limit (days)": "حد الحمل (أيام)",
    "Worst case": "أسوأ حالة",
    "Your projects": "مشاريعك",
    "Your role": "دورك",
    "Your saved plan has not changed.": "خطتك المحفوظة لم تتغير.",
    "can only start after": "لا تبدأ إلا بعد",
    "waits for": "تنتظر",
    "Deadline at risk: less than even odds of finishing on time": "الموعد النهائي في خطر: فرصة الانتهاء أقل من النصف",
    "On plan, but the deadline is tight": "على الخطة، لكن الموعد النهائي ضيق",
    "On track": "على المسار الصحيح",
    "Set a project deadline to see your on-time chance.": "حدّد موعداً نهائياً للمشروع لترى فرصتك في الانتهاء بالوقت.",
    "No projects yet. Create your first one to start planning.": "لا توجد مشاريع بعد. أنشئ أول مشروع وابدأ التخطيط.",
    "This project has no tasks yet.": "المشروع ده لسه مفيهوش مهام.",
    "Add the first task": "أضف أول مهمة",
    "to see the forecast.": "لتشوف التوقع.",
    "No tasks yet.": "لا توجد مهام بعد.",
    'Use "Add a task" above to start.': 'استخدم "إضافة مهمة" فوق للبدء.',
    "No dependencies yet, so every task could start on day 1.": "لا توجد اعتماديات بعد، فأي مهمة تقدر تبدأ من اليوم الأول.",
    "No task can move without putting the finish date at risk. Consider raising a limit or cutting scope.": "لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق.",
    "Everyone can always see and update their own tasks. Only the manager sees other people's commitment points and approves them.": "الجميع يرى مهامه ويحدّثها دائماً. المدير فقط يرى نقاط التزام الآخرين ويعتمدها.",
    # ------------------------------------------------------------- messages ----
    "Account created. Sign in to continue.": "تم إنشاء الحساب. سجّل الدخول للمتابعة.",
    "Email or password is incorrect.": "البريد أو كلمة المرور غير صحيحة.",
    "Project created. Add your first tasks.": "تم إنشاء المشروع. أضف أولى مهامك.",
    "Task added.": "تمت إضافة المهمة.",
    "Task updated.": "تم تحديث المهمة.",
    "Pick both tasks.": "اختر المهمتين.",
    "Both tasks must belong to this project.": "يجب أن تنتمي المهمتان لهذا المشروع.",
    "A task can't depend on itself.": "لا يمكن لمهمة أن تعتمد على نفسها.",
    "That dependency already exists.": "هذه الاعتمادية موجودة بالفعل.",
    "Dependency removed.": "تمت إزالة الاعتمادية.",
    "Workload limit must be a whole number of days, 1 or more.": "يجب أن يكون حد الحمل عدداً صحيحاً من الأيام، 1 أو أكثر.",
    "No Tempo account uses that email. Ask them to register first.": "لا يوجد حساب Tempo بهذا البريد. اطلب منه التسجيل أولاً.",
    "Workload limit updated.": "تم تحديث حد الحمل.",
    "Suggestion dismissed. Assignments are unchanged.": "تم تجاهل الاقتراح. التكليفات كما هي.",
    "Task reassigned.": "تمت إعادة إسناد المهمة.",
    "Enter the dates in a valid format.": "أدخل التواريخ بصيغة صحيحة.",
    "Give the project a name.": "أعطِ المشروع اسماً.",
    "Pick one of the weekend options.": "اختر أحد خيارات العطلة.",
    "The deadline can't be before the start date.": "لا يمكن أن يسبق الموعد النهائي تاريخ البداية.",
    "Duration must be a whole number of days, 1 or more.": "يجب أن تكون المدة عدداً صحيحاً من الأيام، 1 أو أكثر.",
    "Best case must be a whole number of days, 1 or more.": "يجب أن تكون أفضل حالة عدداً صحيحاً من الأيام، 1 أو أكثر.",
    "Worst case must be a whole number of days, 1 or more.": "يجب أن تكون أسوأ حالة عدداً صحيحاً من الأيام، 1 أو أكثر.",
    "Progress must be a number from 0 to 100.": "يجب أن يكون التقدم رقماً من 0 إلى 100.",
    "Revised duration must be a whole number of days, 1 or more.": "يجب أن تكون المدة المعدّلة عدداً صحيحاً من الأيام، 1 أو أكثر.",
    "Delay must be a whole number of days, 0 or more.": "يجب أن يكون التأخير عدداً صحيحاً من الأيام، 0 أو أكثر.",
    "Pick a task and enter its delay in days.": "اختر مهمة وأدخل تأخيرها بالأيام.",
    "Enter your name.": "أدخل اسمك.",
    "Enter a valid email address.": "أدخل بريداً إلكترونياً صحيحاً.",
    "Use a password with at least 6 characters.": "استخدم كلمة مرور من 6 أحرف على الأقل.",
    "That email is already registered. Sign in instead.": "هذا البريد مسجّل بالفعل. سجّل الدخول بدلاً من ذلك.",
    "Give the task a title.": "أعطِ المهمة عنواناً.",
    "Best case can't be longer than the expected duration.": "أفضل حالة لا يمكن أن تكون أطول من المدة المتوقعة.",
    "Worst case can't be shorter than the expected duration.": "أسوأ حالة لا يمكن أن تكون أقصر من المدة المتوقعة.",
    "Pick a priority: Low, Medium or High.": "اختر أولوية: منخفضة أو متوسطة أو عالية.",
    "Pick a valid status.": "اختر حالة صحيحة.",
    "Pick an assignee from the team list.": "اختر المسؤول من قائمة الفريق.",
    "Cancelled tasks can't be part of a dependency.": "لا يمكن ربط الاعتمادية بمهمة ملغاة.",
    "(no longer applies: the task is cancelled)": "(لا تنطبق الآن: المهمة ملغاة)",
    "That task doesn't exist in this project.": "هذه المهمة غير موجودة في المشروع ده.",
    "Your session expired or the form is not valid. Go back, reload the page and try again.": "انتهت جلستك أو الفورم غير صالح. ارجع، حدّث الصفحة وجرّب تاني.",
    "This page does not exist.": "الصفحة دي مش موجودة.",
    "You do not have access to this page.": "مالكش صلاحية تدخل الصفحة دي.",
    "Go to my projects": "روح لمشاريعي",
    "Something went wrong with this request.": "في حاجة غلط في الطلب ده.",
    # ------------------------------------------------------------- my tasks ----
    "Board": "اللوحة",
    "Drag cards between columns to update status.": "اسحب البطاقات بين الأعمدة لتحديث الحالة.",
    "Only my tasks": "مهامي فقط",
    "Saved": "تم الحفظ",
    "You can only move your own tasks.": "تستطيع نقل مهامك فقط.",
    "Could not save. Try again.": "تعذّر الحفظ. حاول مجدداً.",
    "Move to": "انقل إلى",
    "My tasks": "مهامي",
    "Everything assigned to you across all projects, in the order it needs attention.": "كل ما أُسند إليك عبر جميع المشاريع، مرتباً حسب الأهمية.",
    "Overdue": "متأخرة",
    "Due today": "مستحقة اليوم",
    "This week": "هذا الأسبوع",
    "Later": "لاحقاً",
    "Mark done": "تم",
    "Start now": "ابدأ الآن",
    "+25% progress": "+25% تقدم",
    "Nothing assigned to you yet. When a manager gives you tasks they show up here.": "لم يُسند إليك شيء بعد. عندما يكلّفك المدير بمهام ستظهر هنا.",
    "Marked as done.": "تم إنجاز المهمة.",
    "Task started.": "بدأت المهمة.",
    "Progress updated.": "تم تحديث التقدم.",
    "A delay here moves the deadline": "أي تأخير هنا يؤخر الموعد النهائي",
    "Open project": "فتح المشروع",
    "Not set": "غير محدد",
    "Edit task": "تعديل المهمة",
    "Peak load": "أقصى حمل",
    "No one is over their workload limit, so there is nothing to rebalance.": "لا أحد فوق حد حمله، فلا شيء لإعادة توزيعه.",
    "No one is over their workload limit.": "لا أحد فوق حد حمله.",
    "Submit work": "سلّم الشغل",
    "Due": "الاستحقاق",
    "Due ": "الاستحقاق ",
    # --------------------------------------------------------------- board -----
    "Performance": "الأداء",
    "What is this board?": "ما هذه اللوحة؟",
    "The board is your project on one screen. Every task is a card, and each column is a stage. When work moves forward, move its card to the next column. That is the only thing you need to do.": "اللوحة هي مشروعك كله على شاشة واحدة. كل مهمة بطاقة، وكل عمود مرحلة. عندما يتقدم العمل انقل بطاقته إلى العمود التالي. هذا كل ما عليك فعله.",
    "Not started yet.": "لم تبدأ بعد.",
    "Someone is working on it now.": "هناك من يعمل عليها الآن.",
    "Stuck: waiting for something or someone.": "متوقفة: تنتظر شيئاً أو شخصاً.",
    "Finished. Tempo records the date to judge if it was on time.": "انتهت. يسجّل Tempo التاريخ ليحكم هل كانت في الموعد.",
    'Drag a card, or use the small menu on the card (it also works on a phone). You can only move your own tasks unless the manager gave you more access. A red edge means the task is critical: a delay moves the finish date. An amber edge means it is nearly critical. A red "Late" tag means the task is past its due date.': 'اسحب البطاقة، أو استخدم القائمة الصغيرة على البطاقة (تعمل على الموبايل أيضاً). لا تستطيع نقل إلا مهامك ما لم يمنحك المدير صلاحية أكبر. الحافة الحمراء تعني مهمة حرجة: أي تأخير يؤخر الانتهاء. الحافة الكهرمانية تعني شبه حرجة. وعلامة "متأخرة" الحمراء تعني أن المهمة تجاوزت موعدها.',
    "Late": "متأخرة",
    "Skill needed (optional)": "المهارة المطلوبة (اختياري)",
    "Used to pick the best person when this task runs late.": "تُستخدم لاختيار أنسب شخص عندما تتأخر هذه المهمة.",
    "A skill name can be at most 40 characters.": "اسم المهارة 40 حرفاً كحد أقصى.",
    "Delete this task and its dependency links?": "تحذف المهمة وروابط اعتمادياتها؟",
    # ---------------------------------------------------------------- team -----
    "Job and duties": "الوظيفة والمهام",
    "Skills": "المهارات",
    "Commitment": "الالتزام",
    "Can be replaced by": "يحل محله",
    "Access": "الصلاحيات",
    "No job title yet": "لا يوجد مسمى وظيفي بعد",
    "No skills yet": "لا توجد مهارات بعد",
    "Add skills to get suggestions": "أضف مهارات لتظهر الاقتراحات",
    "Full access": "صلاحية كاملة",
    "Manage tasks": "إدارة المهام",
    "Own tasks only": "مهامه فقط",
    "Sees whole project": "يرى المشروع كله",
    "My tasks page only": "صفحة مهامي فقط",
    "Sees reports": "يرى التقارير",
    "No reports": "بلا تقارير",
    "Edit profile": "تعديل الملف",
    "Commitment starts at 100. It goes down for late work and up for work finished on time, but only after the manager approves each change.": "يبدأ الالتزام من 100. ينقص مع التأخير ويزيد مع الإنجاز في الموعد، لكن فقط بعد أن يعتمد المدير كل تغيير.",
    "Set what this person does, how good they are at each skill, who covers for them and what they can access.": "حدّد ما يعمله هذا الشخص، ومستواه في كل مهارة، ومن يحل محله، وماذا يستطيع الوصول إليه.",
    "Tell the team what you work on and which skills you have. Your manager rates each skill.": "اكتب للفريق ما تعمل عليه ومهاراتك. مديرك هو من يقيّم كل مهارة.",
    "Job": "الوظيفة",
    "Job title": "المسمى الوظيفي",
    "What exactly do they work on?": "على ماذا يعمل بالتحديد؟",
    "Who covers for them?": "من يحل محله؟",
    "Let Tempo suggest": "اترك Tempo يقترح",
    "Can see the whole project (Overview, Tasks, Board, Team, Schedule)": "يرى المشروع كله (نظرة عامة، المهام، اللوحة، الفريق، الجدول)",
    "Can see What-if and Report": "يرى ماذا لو والتقرير",
    "Can add, edit and delete tasks and dependencies": "يضيف المهام ويعدّلها ويحذفها ويدير الاعتماديات",
    "Managers always have full access.": "المدير لديه صلاحية كاملة دائماً.",
    "Level (1 to 5)": "المستوى (1 إلى 5)",
    "Level": "المستوى",
    "Not rated": "غير مقيّم",
    "Not rated yet": "لم يُقيَّم بعد",
    "Add a skill": "إضافة مهارة",
    "Add skill": "إضافة مهارة",
    "No skills yet.": "لا توجد مهارات بعد.",
    "Skill": "المهارة",
    "1 = learning, 3 = solid, 5 = expert. Tempo uses the levels to choose who takes over late work.": "1 = يتعلم، 3 = متمكن، 5 = خبير. يستخدم Tempo المستويات لاختيار من يتسلّم العمل المتأخر.",
    "Backend developer": "مطور باك إند",
    # ----------------------------------------------------------- performance ---
    "Commitment points show who delivers on time. Tempo only suggests changes; nothing counts until you approve it.": "نقاط الالتزام تُظهر من يسلّم في الموعد. Tempo يقترح فقط؛ ولا يُحتسب شيء حتى تعتمده.",
    "Your commitment points for this project. The manager approves every change.": "نقاط التزامك في هذا المشروع. المدير يعتمد كل تغيير.",
    "Commitment points": "نقاط الالتزام",
    "Points": "النقاط",
    "Rating": "التقييم",
    "Waiting for approval": "في انتظار الاعتماد",
    "Excellent": "ممتاز",
    "Good": "جيد",
    "Needs attention": "يحتاج متابعة",
    "At risk": "في خطر",
    "Everyone starts at 100. Late work costs points (more for high priority and critical tasks, up to 20 per task). Finishing on time earns a few back. The score stays between 0 and 100.": "الجميع يبدأ من 100. التأخير يخصم نقاطاً (أكثر للمهام العالية الأولوية والحرجة، حتى 20 للمهمة). والإنجاز في الموعد يعيد بعضها. الدرجة تبقى بين 0 و100.",
    "Late work to hand over": "عمل متأخر يحتاج من يتسلّمه",
    "These tasks are past their due date. Tempo ranks the people who can take over by skill, commitment points and free time. The new owner gets a fresh due date, so they are not blamed for the delay.": "هذه المهام تجاوزت موعدها. يرتّب Tempo من يستطيع تسلّمها حسب المهارة ونقاط الالتزام والوقت المتاح. المالك الجديد يحصل على موعد جديد فلا يُحاسب على التأخير.",
    "Hand over": "تسليم",
    "Nobody else on the team can take this one.": "لا أحد آخر في الفريق يستطيع تسلّم هذه المهمة.",
    "Not enough free time": "لا يوجد وقت كافٍ",
    "Suggested changes": "تغييرات مقترحة",
    "Changes waiting for approval": "تغييرات تنتظر الاعتماد",
    "Person": "الشخص",
    "Why": "السبب",
    "Approve": "اعتماد",
    "Nothing is waiting.": "لا شيء في الانتظار.",
    "History": "السجل",
    "Decision": "القرار",
    "Approved": "معتمد",
    "Dismissed": "مُتجاهَل",
    "Reject": "رفض",
    "Finished on or before its due date": "أُنجزت في موعدها أو قبله",
    "Profile saved.": "تم حفظ الملف.",
    "Skill added.": "تمت إضافة المهارة.",
    "Skill rated.": "تم تقييم المهارة.",
    "Skill removed.": "تمت إزالة المهارة.",
    "That skill is already on the list.": "هذه المهارة موجودة بالفعل.",
    "Write a skill name (up to 40 characters).": "اكتب اسم المهارة (حتى 40 حرفاً).",
    "Pick a level from 1 to 5.": "اختر مستوى من 1 إلى 5.",
    "Pick the backup from the team list.": "اختر البديل من قائمة الفريق.",
    "Keep the job title under 60 characters and the duties under 500.": "اجعل المسمى الوظيفي أقل من 60 حرفاً والمهام أقل من 500.",
    "Approved. The points now count.": "تم الاعتماد. النقاط تُحتسب الآن.",
    "Dismissed. No points change.": "تم التجاهل. لا تغيير في النقاط.",
    "That suggestion was already decided.": "تم البت في هذا الاقتراح من قبل.",
    "Points must be a whole number from -50 to 50.": "يجب أن تكون النقاط عدداً صحيحاً من -50 إلى 50.",
    # --------------------------------------------------------- notifications ---
    "Notifications": "الإشعارات",
    "Tempo emails each member their progress and warns them before a deadline. You get a daily summary and a warning when the client deadline is at risk.": "يرسل Tempo لكل عضو تقدمه على الإيميل وينبّهه قبل الموعد النهائي. وتصلك أنت ملخص يومي وتحذير عندما يكون موعد العميل مهدداً.",
    "Email status": "حالة الإيميل",
    "Ready": "جاهز",
    "Not set up": "غير مُعدّ",
    "your mail server": "سيرفر الإيميل بتاعك",
    "App Password": "App Password",
    "Alerts are prepared and saved below, and go out as soon as email is set up.": "التنبيهات تُجهَّز وتُحفظ بالأسفل، وتُرسل فور إعداد الإيميل.",
    "Send alerts now": "إرسال التنبيهات الآن",
    "Send a test email to me": "أرسل لي رسالة اختبار",
    "How to set up email (Gmail)": "كيف تُعدّ الإيميل (Gmail)",
    "On the sender Gmail account turn on 2-Step Verification, then create an App Password.": "في حساب Gmail المُرسِل فعّل التحقق بخطوتين ثم أنشئ App Password.",
    "To send the daily alerts by themselves, schedule": "لإرسال التنبيهات اليومية تلقائياً، جدول الأمر",
    "once a day (Windows Task Scheduler).": "مرة يومياً (Windows Task Scheduler).",
    "Recent emails": "آخر الرسائل",
    "When": "الوقت",
    "To": "إلى",
    "Type": "النوع",
    "Subject": "الموضوع",
    "Sent": "أُرسلت",
    "Waiting": "في الانتظار",
    "Failed": "فشلت",
    "Skipped": "تم تخطيها",
    'No emails yet. Press "Send alerts now" to prepare the first ones.': 'لا توجد رسائل بعد. اضغط "إرسال التنبيهات الآن" لتجهيز أول رسالة.',
    "Email me my daily progress and deadline warnings": "أرسل لي تقدمي اليومي وتحذيرات المواعيد على الإيميل",
    "Salary deductions": "خصومات المرتب",
    "Tempo never decides or applies a deduction. You write the amount, confirm it, and only then the person gets an email with your decision.": "لا يقرر Tempo أي خصم ولا يطبقه. أنت تكتب القيمة وتؤكدها، وبعدها فقط يصل الشخص إيميل بقرارك.",
    "Task (optional)": "المهمة (اختياري)",
    "The member turned emails off": "العضو قفل الإيميلات",
    "SMTP is not set up": "إعدادات SMTP مش مظبوطة",
    "No task": "بدون مهمة",
    "Amount": "القيمة",
    "Currency": "العملة",
    "Note to the person": "ملاحظة للشخص",
    "Record and notify": "سجّل وأرسل إشعاراً",
    "Check your company policy and local labour rules before deducting pay. Tempo only keeps the record and sends the notice.": "راجع سياسة شركتك وقوانين العمل المحلية قبل خصم أي أجر. Tempo يحتفظ بالسجل ويرسل الإشعار فقط.",
    "Date": "التاريخ",
    "Confirmed": "مؤكد",
    "Cancelled": "ملغى",
    "No deductions recorded.": "لا توجد خصومات مسجلة.",
    "Deduction recorded and the member was notified.": "تم تسجيل الخصم وإشعار العضو.",
    "Deduction cancelled.": "تم إلغاء الخصم.",
    "Pick a person and write the amount as a number.": "اختر شخصاً واكتب القيمة كرقم.",
    "Check the person, the amount (more than 0) and keep the note under 300 characters.": "تحقق من الشخص والقيمة (أكبر من 0) وأبقِ الملاحظة أقل من 300 حرف.",
    "Test email sent to your account email.": "تم إرسال رسالة الاختبار إلى إيميل حسابك.",
    "Email is not set up yet. Set the TEMPO_SMTP_* variables and restart (see the box below).": "الإيميل غير مُعدّ بعد. اضبط متغيرات TEMPO_SMTP_* وأعد التشغيل (انظر الصندوق بالأسفل).",
    "The test email failed. See the error in the log below.": "فشلت رسالة الاختبار. شاهد الخطأ في السجل بالأسفل.",
    "Before running the app, set these in PowerShell (never put them in the code or on GitHub):": "قبل تشغيل التطبيق اضبط هذه القيم في PowerShell (لا تضعها أبداً في الكود ولا على GitHub):",
    "Note": "ملاحظة",
    "Assignment": "تعيين مهمة",
    "Daily summary": "ملخص يومي",
    "Deadline warning": "تحذير موعد",
    "Late task": "مهمة متأخرة",
    "Manager summary": "ملخص المدير",
    "Client deadline": "موعد العميل",
    "Deduction": "خصم",
    "Test": "اختبار",
    # --------------------------------------------------------------- review ----
    "Acceptance criteria": "معايير القبول",
    "One criterion per line": "معيار واحد في كل سطر",
    "Save criteria": "حفظ المعايير",
    "Analyze": "تحليل",
    "Public GitHub repository or Google Drive file link": "لينك ريبو GitHub عام أو ملف Google Drive",
    "or upload a file from your computer (PDF, Word, a zip of the project, or a code file)": "أو ارفع ملف من جهازك (PDF أو Word أو zip للمشروع أو ملف كود)",
    "If an AI key is set, file contents are sent to Google Gemini.": "لو مفتاح الـ AI متظبط، محتوى الملف بيتبعت لـ Google Gemini.",
    "Review work": "مراجعة الشغل",
    "Approved progress (%)": "التقدم المعتمد (%)",
    "The manager has to add acceptance criteria first.": "المدير لازم يضيف معايير القبول الأول.",
    "Could not read the link. Check that it is public, or try again later.": "مش قادر أقرا اللينك. اتأكد إنه عام، أو جرّب تاني بعد شوية.",
    "Enter a public repository link like https://github.com/owner/repo": "اكتب لينك ريبو عام زي https://github.com/owner/repo",
    "Use a Google Docs, Sheets, Slides or Drive file link (folders are not supported).": "استخدم لينك Google Docs أو Sheets أو Slides أو ملف Drive (المجلدات مش مدعومة).",
    "The file is not public. Share it as 'Anyone with the link'.": 'الملف مش عام. شاركه بـ "أي حد عنده اللينك".',
    "Could not read this file. Use PDF, Word, a zip of the project, or a text/code file.": "مش قادر أقرا الملف ده. استخدم PDF أو Word أو zip للمشروع أو ملف نص/كود.",
    "met": "متحقق",
    "partial": "جزئي",
    "missing": "ناقص",
    "rules (low confidence)": "قواعد بسيطة (ثقة أقل)",
    "Keyword match only. The manager should check the work.": "مطابقة كلمات فقط. المدير يراجع الشغل بنفسه.",
    "No matching file or word": "لا يوجد ملف أو كلمة مطابقة",
    "pending": "في الانتظار",
    "approved": "معتمد",
    "rejected": "مرفوض",
    # -------------------------------------------------------------- planner ----
    "Plan": "الخطة",
    "Advisor": "حلول المدير",
    "Check the task values and try again.": "راجع قيم المهام وجرّب تاني.",
    "The deadline is not a valid date.": "الموعد النهائي مش تاريخ صحيح.",
    "Plan added. You can edit any task.": "تمت إضافة الخطة. تقدر تعدّل أي مهمة.",
    "AI is not available. Check the GEMINI_API_KEY; the rule-based suggestions still work.": "الـ AI مش متاح. راجع GEMINI_API_KEY؛ الاقتراحات بالقواعد لسه شغالة.",
    # --------------------------------------------- sentences with data inside ---
    'Deleted "{title}" and its dependency links.': 'تم حذف "{title}" وروابط اعتمادياتها.',
    "Circular dependency: this would create the loop {loop} ({chain}).": "اعتمادية دائرية: ده هيعمل حلقة {loop} ({chain}).",
    '"{successor}" now waits for "{predecessor}".': '"{successor}" بقت تنتظر "{predecessor}".',
    "{name} is already on this project.": "{name} موجود بالفعل في المشروع ده.",
    "{name} joined the project.": "انضم {name} للمشروع.",
    "{queued} new alert(s) prepared. Sent {sent}, failed {failed}, waiting for email setup {waiting}.": "تم تجهيز {queued} تنبيه جديد. أُرسل {sent}، فشل {failed}، في انتظار إعداد الإيميل {waiting}.",
    "Planned days": "الأيام المخططة",
    "Current days": "الأيام الحالية",
    "yes": "نعم",
    "no": "لا",
    "match": "مطابقة",
    "to": "إلى",
    "Review": "المراجعة",
    "{range} · {days}d": "{range} · {days} يوم",
    "{name} has {load} days of remaining work against a limit of {limit} ({excess} over).": "{name} عليه {load} يوم عمل متبقي مقابل حد {limit} (زيادة {excess}).",
    "{title}: {start} to {finish} ({days} days)": "{title}: من {start} إلى {finish} ({days} أيام)",
    # -------------------------------------------------------------- planner ----
    "Suggest a plan": "اقترح الخطة",
    "Solutions for the manager": "حلول للمدير",
    "Suggest tasks and a deadline": "اقتراح المهام والديدلاين",
    "Project description": "وصف المشروع",
    "Size": "الحجم",
    "Small": "صغير",
    "Medium": "متوسط",
    "Large": "كبير",
    "Building the plan, this can take up to 30 seconds…": "جاري تجهيز الخطة، ممكن تاخد لحد 30 ثانية…",
    "Source: {source} · {days} working days, and with the safety margin {total}": "المصدر: {source} · المدة {days} يوم عمل، ومع هامش الأمان {total}",
    "Add": "إضافة",
    "After": "بعد",
    "Set this deadline": "اعتمد الديدلاين",
    "Current deadline: {date}": "الموعد الحالي: {date}",
    "Add the selected tasks": "أضف المهام المختارة",
    "Suggested solutions for the manager": "حلول مقترحة للمدير",
    "Edit the task": "عدّل المهمة",
    "Ask about a specific problem (optional)": "اسأل عن مشكلة معينة (اختياري)",
    "Member and task names are sent to Google Gemini.": "أسماء الأعضاء والمهام تُرسل إلى Google Gemini.",
    "AI suggestions": "اقتراحات AI",
    "No tasks yet. Start by suggesting a plan from the project description.": "لا توجد مهام بعد. ابدأ باقتراح خطة من وصف المشروع.",
    '"{task}" has no owner.': "«{task}» بدون مسؤول.",
    "Best fit: {name}.": "الأنسب: {name}.",
    '"{task}" is late.': "«{task}» متأخرة.",
    "Suggest handing it to {name} or adding them as a helper.": "اقترح نقلها إلى {name} أو إضافته مساعداً.",
    "{name} carries more than their workload limit. Spread some of their tasks or raise the limit.": "{name} عليه حمل أعلى من حده. وزّع جزءاً من مهامه أو راجع الحد.",
    "The forecast finishes {days} after the client deadline. Cut the scope, rebalance the critical path or "
    "negotiate the date.": "الانتهاء المتوقع بعد موعد العميل بـ {days}. قلّل النطاق أو أعد توزيع المسار الحرج أو تفاوض على الموعد.",
    "No visible problems right now.": "لا توجد مشاكل ظاهرة الآن.",
    "Requirements analysis": "تحليل المتطلبات",
    "Interface design": "تصميم الواجهات",
    "Database design": "تصميم قاعدة البيانات",
    "Back-end code": "برمجة الخادم",
    "Front-end code": "برمجة الواجهة",
    "Integration and testing": "الربط والاختبار",
    "Documentation and handover": "التوثيق والتسليم",
    "Online payment": "الدفع الإلكتروني",
    "Mobile app": "تطبيق الموبايل",
    "Reports and a dashboard": "التقارير ولوحة المتابعة",
    # ---------------------------------------------------------- chart labels ---
    "Gantt chart of the project schedule": "مخطط Gantt لجدول المشروع",
    "Task dependency graph": "مخطط اعتماديات المهام",
    "Day {from} to {to} · slack {slack}d": "من اليوم {from} إلى {to} · الفُسحة {slack} يوم",
    "{title}: day {from} to {to}, slack {slack}d, {progress}% done": "{title}: من اليوم {from} إلى {to}، الفُسحة {slack} يوم، {progress}% منجز",
}

_WEEKDAY_DATE = r"((?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) )?\d{1,2} \w{3} \d{4})"
_WEEKDAY_DAY = r"((?:(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) )?\d{1,2} \w{3})"

PATTERNS_EXTRA = [
    (r"Performance - (.+)", "الأداء - {0}"),
    (r"(.+) \((\d+)% match\)", "{0} (مطابقة {1}%)"),
    (r"\((\d+)% match\)", "({0}% مطابقة)"),
    (r"(\d+) working day\(s\) late", lambda n: "متأخرة " + days_work(n)),
    (
        r"That is (\d+) working day\(s\) past your deadline\.",
        lambda n: "ده يعني إنك بعد الموعد النهائي بـ " + days_work(n) + ".",
    ),
    (r"These tasks become critical: (.+)\.", "المهام دي بقت حرجة: {0}."),
    (r"The delay is absorbed\.", "التأخير اتمتص."),
    (
        r"It fits inside the slack, so the finish date doesn't move\.",
        "اتظبط جوه الفُسحة، فتاريخ الانتهاء مش هيتحرك.",
    ),
    (r"No delay was applied, so nothing changes\.", "مفيش تأخير اتطبق، فمفيش أي تغيير."),
    (r"Needs (.+)", "تحتاج {0}"),
    (r"Skill (\d)/5", "المهارة {0}/5"),
    (r"(-?\d+) points", "{0} نقطة"),
    (r"(-?[\d.]+)d free", lambda n: days_plain(n) + " متاح"),
    (r"Due (\d+ \w{3})", "الاستحقاق {0}"),
    (r"Finished (\d+) working day\(s\) after its due date", lambda n: "أُنجزت بعد موعدها بـ " + days_work(n)),
    (
        r"Still open, (\d+) working day\(s\) past its due date",
        lambda n: "ما زالت مفتوحة، تجاوزت موعدها بـ " + days_work(n),
    ),
    (r"Notifications - (.+)", "الإشعارات - {0}"),
    (
        r"Sent (\d+) · Waiting for setup (\d+) · Failed (\d+)\. Nothing is ever sent twice\.",
        "أُرسلت {0} · في انتظار الإعداد {1} · فشلت {2}. لا يُرسل أي شيء مرتين.",
    ),
    (r"Emails are sent through (.+)\.", "تُرسل الرسائل عبر {t0}."),
    (
        r"(\d+) new alert\(s\) prepared\. Sent (\d+), failed (\d+), waiting for email setup (\d+)\.",
        "تم تجهيز {0} تنبيه جديد. أُرسل {1}، فشل {2}، في انتظار إعداد الإيميل {3}.",
    ),
    (r"Recorded progress: (\d+)%", "التقدم المسجّل: {0}%"),
    (r"Estimate: (\d+)%", "التقدير: {0}%"),
    (r"Check this: the member reported (\d+)%\.", "راجع ده: العضو قال إنه خلّص {0}%."),
    (r"AI \((.+)\)", "AI ({0})"),
    (
        r"If this task will take longer than (\d+) day\(s\), enter the new total in \"Revised days\" so the forecast updates\.",
        'لو المهمة دي هتاخد أكتر من {0} يوم، اكتب الإجمالي الجديد في "الأيام المعدّلة" عشان التوقع يتحدّث.',
    ),
]

PATTERNS = [
    (re.compile(p, re.S), r)
    for p, r in [
        (r"(Sign in|Create account|Projects|My tasks) - Tempo", "{t0} - Tempo"),
        (
            r"(Tasks|Board|Team|Schedule|Report|What-if and risk|Edit task|Plan|Advisor|Review) - (.+)",
            "{t0} - {1}",
        ),
        (r"Status report: (.+)", "تقرير الحالة: {0}"),
        (
            r"Slipping: (\d+) working day\(s\) behind the original plan",
            lambda n: "متأخر " + days_work(n) + " عن الخطة الأصلية",
        ),
        (
            r"Deadline at risk: the forecast lands (\d+) working day\(s\) late",
            lambda n: "الموعد النهائي في خطر: التوقع متأخر " + days_work(n),
        ),
        (
            r"Taking longer than planned: (.+?)\. (\d+)% chance of finishing by the deadline\.",
            "تستغرق وقتاً أطول من المخطط: {0}. فرصة الانتهاء قبل الموعد {1}%.",
        ),
        (r"Taking longer than planned: (.+)\.", "تستغرق وقتاً أطول من المخطط: {0}."),
        (r"(\d+)% chance of finishing by the deadline\.", "فرصة الانتهاء قبل الموعد النهائي {0}%."),
        (
            r"The project finishes (\d+) working day\(s\) later\.",
            lambda n: "ينتهي المشروع بعد " + days_work(n) + ".",
        ),
        (r"Overall progress: (\d+)%", "التقدم الكلي: {0}%"),
        (r"Workload limit for (.+)", "حد الحمل لـ {0}"),
        (
            r"([\d.]+)d remaining of (\d+)d limit",
            lambda w, limit: "متبقي " + days_plain(w) + " من حد " + days_plain(limit),
        ),
        (r"(\d+)% of runs", "{0}% من المحاولات"),
        (r"Day (\d+): (\d+) runs", "اليوم {0}: {1} محاولة"),
        (r"Day (\d+)( \(\+\d+\))?", "اليوم {0}{1}"),
        (r"now (\d+)", "الآن {0}"),
        (r"of (\d+) simulated runs finished by (.+)\.", "من {0} محاولة محاكاة انتهت بحلول {1}."),
        (
            r"(.+) has ([\d.]+) days of remaining work against a limit of (\d+) \(([\d.]+) over\)\.",
            "{0} لديه {1} يوم من العمل المتبقي مقابل حد {2} (زيادة {3}).",
        ),
        (
            r"(.+) goes from ([\d.]+)d to ([\d.]+)d \(limit (\d+)d\); (.+) goes from ([\d.]+)d to ([\d.]+)d\. The task has (\d+)d of slack\.",
            lambda who, a, b, limit, who2, a2, b2, slack: (
                f"{who} من {days_plain(a)} إلى {days_plain(b)} (الحد {days_plain(limit)})؛ و{who2} من {days_plain(a2)} إلى {days_plain(b2)}. فُسحة المهمة {days_plain(slack)}."
            ),
        ),
        (r"Move \"(.+)\" from (.+) to (.+)", 'انقل "{0}" من {1} إلى {2}'),
        (r"(.+): (\d+ \w{3}) to (\d+ \w{3}) \((\d+) days?\), (.+)", "{0}: من {1} إلى {2} ({3} أيام)، {4}"),
        (r"(\d+ \w{3}) to (\d+ \w{3}) · (\d+)d", "{0} إلى {1} · {2} يوم"),
        (r"(\d+ \w{3}) to (\d+ \w{3}) \((\d+) days?\)", "{0} إلى {1} ({2} أيام)"),
        (_WEEKDAY_DATE + r" to " + _WEEKDAY_DATE, "{0} إلى {1}"),
        (_WEEKDAY_DAY + r" to " + _WEEKDAY_DAY, "{0} إلى {1}"),
        (
            r"Generated (.+)\. Use your browser's print dialog to save as PDF\.",
            "تم الإنشاء {0}. استخدم نافذة الطباعة في المتصفح للحفظ كـ PDF.",
        ),
        (r"Deleted \"(.+)\" and its dependency links\.", 'تم حذف "{0}" وروابط اعتمادياتها.'),
        (r"\"(.+)\" now waits for \"(.+)\"\.", '"{0}" الآن تنتظر "{1}".'),
        (r"(.+) is already on this project\.", "{0} موجود بالفعل في هذا المشروع."),
        (r"(.+) joined the project\.", "انضم {0} إلى المشروع."),
        (r"Circular dependency: (.+)", "اعتمادية دائرية: {0}"),
        (r"(High|Medium|Low) (\d+)", "{t0} {1}"),
        (
            r"([\d.]+)d at once · (\d+)d limit",
            lambda w, limit: days_plain(w) + " في وقت واحد · حد " + days_plain(limit),
        ),
        (r"(\d+) days", lambda n: days_plain(n)),
        (r"(-?[\d.]+)d", lambda n: days_plain(n)),
        (
            r"(.+) is over the limit\. No task can move without putting the finish date at risk\. Consider raising a limit or cutting scope\.",
            "{0} فوق حد الحمل. لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق.",
        ),
        (
            r"(.+) are over the limit\. No task can move without putting the finish date at risk\. Consider raising a limit or cutting scope\.",
            "{0} فوق حد الحمل. لا يمكن نقل أي مهمة دون تعريض تاريخ الانتهاء للخطر. فكّر في رفع الحد أو تقليل النطاق.",
        ),
        *PATTERNS_EXTRA,
    ]
]

DAYS = {
    "Mon": "الإثنين",
    "Tue": "الثلاثاء",
    "Wed": "الأربعاء",
    "Thu": "الخميس",
    "Fri": "الجمعة",
    "Sat": "السبت",
    "Sun": "الأحد",
}
MONTHS = {
    "Jan": "يناير",
    "Feb": "فبراير",
    "Mar": "مارس",
    "Apr": "أبريل",
    "May": "مايو",
    "Jun": "يونيو",
    "Jul": "يوليو",
    "Aug": "أغسطس",
    "Sep": "سبتمبر",
    "Oct": "أكتوبر",
    "Nov": "نوفمبر",
    "Dec": "ديسمبر",
}
_DAY = re.compile(r"\b({})\b(?= \d)".format("|".join(DAYS)))
_MON = re.compile(r"(?<=\d )({})\b".format("|".join(MONTHS)))


def current_lang():
    """The language of the page being built; English outside a request (tests, the CLI)."""
    try:
        from flask import has_request_context, session

        if has_request_context():
            return session.get("lang", DEFAULT_LANG)
    except Exception:  # Flask not importable or no session yet
        pass
    return DEFAULT_LANG


def is_arabic():
    return current_lang() == "ar"


def _count(n):
    """(text, whole) for a day count: a fraction keeps its digits, a whole number picks a plural."""
    text = str(n).strip()
    try:
        value = float(text)
    except ValueError:
        return text, False
    return (text, True) if value == int(value) else (text, False)


def days_plain(n):
    """A count of days the way Arabic counts them: يوم واحد، يومين، 4 أيام، 12 يوم."""
    text, whole = _count(n)
    if not whole:
        return f"{text} يوم"
    n = abs(int(float(text)))
    if n == 1:
        return "يوم واحد"
    if n == 2:
        return "يومين"
    return f"{n} أيام" if 3 <= n <= 10 else f"{n} يوم"


def days_work(n):
    """The same count for working days: 4 أيام عمل، 12 يوم عمل، يوم عمل واحد."""
    text, whole = _count(n)
    if not whole:
        return f"{text} يوم عمل"
    n = abs(int(float(text)))
    if n == 1:
        return "يوم عمل واحد"
    if n == 2:
        return "يومين عمل"
    return f"{n} أيام عمل" if 3 <= n <= 10 else f"{n} يوم عمل"


def day_label(n):
    """A duration label: 4d in English, 4 أيام in Arabic."""
    return days_plain(n) if is_arabic() else f"{n}d"


def t(message, **data):
    """Translate a sentence the Python code builds itself, then fill in its data."""
    text = AR.get(message, message) if is_arabic() else message
    return text.format(**data) if data else text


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
                r = rep(*g) if callable(rep) else rep.format(*g, **{f"t{i}": tr(x) for i, x in enumerate(g)})
                break
    return _dates(r)


# ------------------------------------------------------------------ dates ----
def _as_date(value):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value:
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def date_text(value, lang=DEFAULT_LANG):
    """A date the way the language writes it: 2026-12-22 in English, 22 ديسمبر 2026 in Arabic."""
    d = _as_date(value)
    if d is None:
        return "-"
    if lang == "ar":
        return f"{DAYS[d.strftime('%a')]} {d.day} {MONTHS[d.strftime('%b')]} {d.year}"
    return d.isoformat()


def fmt_date(value):
    """Tue 22 Dec 2026 / الثلاثاء 22 ديسمبر 2026."""
    d = _as_date(value)
    if d is None:
        return "-"
    if is_arabic():
        return f"{DAYS[d.strftime('%a')]} {d.day} {MONTHS[d.strftime('%b')]} {d.year}"
    return d.strftime("%a %d %b %Y")


def fmt_short(value):
    """22 Dec / 22 ديسمبر (a day inside a chart axis or a table)."""
    d = _as_date(value)
    if d is None:
        return "-"
    if is_arabic():
        return f"{d.day} {MONTHS[d.strftime('%b')]}"
    return d.strftime("%d %b")


def date_range(start, end):
    """22 Dec 2026 to 5 Jan 2027 / الثلاثاء 22 ديسمبر 2026 إلى الثلاثاء 5 يناير 2027."""
    return "{} {} {}".format(fmt_date(start), "إلى" if is_arabic() else "to", fmt_date(end))


def fmt_datetime(value):
    """A timestamp from the database: 2026-12-22 23:10, or 22 ديسمبر 2026، 23:10."""
    text = "" if value is None else str(value)
    d = _as_date(text)
    if d is None:
        return text
    clock = text[11:16] if len(text) >= 16 else ""
    if is_arabic():
        stamp = f"{d.day} {MONTHS[d.strftime('%b')]} {d.year}"
        return f"{stamp}، {clock}" if clock else stamp
    return f"{d.isoformat()} {clock}" if clock else d.isoformat()


# ------------------------------------------------------------- the HTML ------
# Templates mark user data with these two characters (the |raw filter), so a task
# called "Save" is never rewritten into Arabic on its way to the page.
RAW_OPEN = "\ue000"
RAW_CLOSE = "\ue001"

_SPLIT = re.compile(r"(<(?:script|style)\b.*?</(?:script|style)>)", re.S | re.I)
_TEXT = re.compile(r">([^<>]+)<")
_ATTR = re.compile(r'\b(placeholder|title|aria-label|alt|data-l|data-confirm)="([^"]+)"')
_OPT = re.compile(r"<option(?![^>]*\bvalue=)([^>]*)>([^<]*)</option>")
_RAW_PART = re.compile(re.escape(RAW_OPEN) + ".*?" + re.escape(RAW_CLOSE), re.S)


def _strip_raw(text):
    return text.replace(RAW_OPEN, "").replace(RAW_CLOSE, "")


def _segment(raw):
    """Translate one run of template text, keeping its surrounding whitespace."""
    core = " ".join(html.unescape(raw).split())
    out = tr(core) if core else core
    if not core or out == core:
        return raw
    lead = raw[: len(raw) - len(raw.lstrip())]
    trail = raw[len(raw.rstrip()) :]
    return lead + html.escape(out, quote=False) + trail


def _text(m):
    raw = m.group(1)
    if RAW_OPEN not in raw and RAW_CLOSE not in raw:
        return ">" + _segment(raw) + "<"
    # A node like 'NAME (85% match)': the user's name stays, the label around it is translated.
    out, pos = [], 0
    for part in _RAW_PART.finditer(raw):
        out.append(_segment(raw[pos : part.start()]))
        out.append(_strip_raw(part.group(0)))
        pos = part.end()
    out.append(_segment(raw[pos:]))
    return ">" + "".join(out) + "<"


def _attr(m):
    if RAW_OPEN in m.group(2) or RAW_CLOSE in m.group(2):
        return f'{m.group(1)}="{_strip_raw(m.group(2))}"'
    core = " ".join(html.unescape(m.group(2)).split())
    return f'{m.group(1)}="{html.escape(tr(core), quote=True)}"'


def translate_html(page):
    """Arabic for every text node and label, except the parts templates marked as user data."""
    parts = _SPLIT.split(page)
    for i in range(0, len(parts), 2):  # odd parts are <script>/<style>: left alone
        c = _OPT.sub(
            lambda m: f'<option value="{m.group(2).strip()}"{m.group(1)}>{m.group(2)}</option>', parts[i]
        )
        c = _ATTR.sub(_attr, c)
        parts[i] = _TEXT.sub(_text, c)
    return "".join(parts)
