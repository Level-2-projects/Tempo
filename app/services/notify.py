"""Writes the emails: daily progress, deadline warnings, manager summary, deduction notices.

Pure functions (no Flask, no database): views and mail_queue pass the analysis in and get
plain {user_id | "managers", kind, subject, body, key} dicts back. The key stops an email from
being sent twice, so running the alerts every hour is safe.
"""

from datetime import timedelta

from ..constants import BLOCKED, COMPLETED, IN_PROGRESS, TO_DO
from ..i18n import date_text, days_plain, days_work
from .bottleneck import INACTIVE
from .performance import days_late, rank_candidates
from .workdays import workdays_between

STR = {
    "ar": {
        "today": "اليوم",
        "tomorrow": "غداً",
        "in_days": "بعد {n}",
        "late_flag": " (متأخرة {n})",
        "soon_flag": " (موعدها {when})",
        "behind_flag": " (المتوقع حتى الآن حوالي {e}%)",
        "d_subject": "[Tempo] ملخصك اليومي - {project}",
        "d_body": 'مرحباً {name}،\n\nهذا ملخص مهامك في مشروع "{project}" بتاريخ {date}:\n\n{lines}\n\n'
        "أنجزت {done} من أصل {total} مهمة.\nنقاط التزامك: {points} من 100.\n\nفريق Tempo",
        "d_line": "- {title}: التقدم {progress}%، الموعد {due}{flags}",
        "w_subject": "[Tempo] تنبيه: موعد مهمتك يقترب - {title}",
        "w_body": 'مرحباً {name}،\n\nمهمة "{title}" في مشروع "{project}" موعدها {when} ({due}).\n'
        "تقدمك الحالي {progress}%{behind}.\n\nإن كان هناك ما يعطلك، أخبر المدير الآن ليساعدك أو يوزع جزءاً من المهمة.\n\nفريق Tempo",
        "w_behind": "، والمتوقع حتى الآن حوالي {e}%",
        "l_subject": "[Tempo] مهمة متأخرة - {title}",
        "l_body": 'مرحباً {name}،\n\nمهمة "{title}" في مشروع "{project}" كان موعدها {due}، وهي متأخرة {n} وتقدمها {progress}%.\n\n'
        "أخبر المدير بوضعك. قد يراجع المدير المهمة ويقرر إعادة توزيعها أو اتخاذ إجراء بحسب سياسة العمل.\n\nفريق Tempo",
        "m_subject": "[Tempo] الملخص اليومي - {project}",
        "m_body": 'ملخص مشروع "{project}" ليوم {date}\n\nالحالة: {status}\nالتقدم الكلي: {progress}%\n'
        "الانتهاء المخطط: {planned} | المتوقع الآن: {forecast}\n{deadline}{chance}\n"
        "المهام: {done} مكتملة، {prog} قيد التنفيذ، {blocked} متوقفة، {todo} لم تبدأ.\n{sections}\nفريق Tempo",
        "status": {
            "ok": "على المسار",
            "warn": "تحذير: تأخر أو ضيق في الوقت",
            "danger": "خطر: الموعد النهائي مهدد",
        },
        "m_deadline": "موعد العميل: {d}\n",
        "m_chance": "فرصة الانتهاء في الموعد: {c}%\n",
        "m_late": "\nمهام متأخرة ({n}):\n{items}\n",
        "m_late_item": "- {title} ({owner}) متأخرة {d}{sugg}",
        "m_sugg": "، يُقترح نقلها إلى {name}",
        "m_soon": "\nمهام موعدها خلال يومين ({n}):\n{items}\n",
        "m_soon_item": "- {title} ({owner}) {when}، التقدم {p}%",
        "m_over": "\nأعضاء فوق طاقتهم: {names}\n",
        "m_pending": "\nاقتراحات تنتظر اعتمادك في صفحة الأداء: {n}\n",
        "c_subject": "[Tempo] تنبيه: موعد العميل مهدد - {project}",
        "c_body": 'موعد العميل لمشروع "{project}": {deadline}.\nالتاريخ المتوقع للانتهاء الآن: {forecast} (بعد الموعد بـ {n}).\n\n'
        'راجع صفحتي "ماذا لو" والأداء، وأعد توزيع المهام المتأخرة لتقليل الفارق.\n\nفريق Tempo',
        "cs_subject": "[Tempo] تنبيه: موعد العميل قريب - {project}",
        "cs_body": 'باقي {n} على موعد العميل ({deadline}) لمشروع "{project}"، والتقدم الكلي {progress}% فقط.\n\nفريق Tempo',
        "a_subject": "[Tempo] تم تعيين مهمة لك - {title}",
        "pri": {"High": "عالية", "Medium": "متوسطة", "Low": "منخفضة"},
        "a_body": 'مرحباً {name}،\n\nتم تعيين مهمة "{title}" لك في مشروع "{project}".\nالأولوية: {priority}. الموعد: {due}.{handover}\n\nفريق Tempo',
        "a_handover": "\nتم تسليمك هذه المهمة من {from_name}، وتم تحديد موعد جديد لها فلن تُحاسَب على التأخر السابق.",
        "p_subject": "[Tempo] تحديث نقاط التزامك",
        "p_body": 'مرحباً {name}،\n\nاعتمد المدير تغييراً بمقدار {points:+d} نقطة بسبب {why} في مهمة "{title}" (مشروع "{project}").\nنقاط التزامك الآن: {total} من 100.\n\nفريق Tempo',
        "p_late": "التأخر",
        "p_ontime": "الإنجاز في الموعد",
        "x_subject": "[Tempo] قرار خصم مسجّل - {project}",
        "x_body": "مرحباً {name}،\n\nسجّل المدير {manager} خصماً بقيمة {amount} {currency}{task}.\nملاحظة المدير: {note}\n\n"
        "هذا إشعار بقرار المدير. لأي استفسار تواصل معه مباشرة.\n\nفريق Tempo",
        "x_task": ' عن مهمة "{title}"',
        "x_nonote": "لا توجد ملاحظة",
        "t_subject": "[Tempo] رسالة اختبار",
        "t_body": "إعدادات البريد تعمل. هذه رسالة اختبار من Tempo.\n\nفريق Tempo",
        "v_subject": "[Tempo] تم اعتماد المراجعة - {title}",
        "v_body": 'مرحباً،\n\nاعتمد المدير مراجعة مهمة "{title}" في مشروع "{project}"، والتقدم المعتمد {progress}%.\n\nفريق Tempo',
    },
    "en": {
        "today": "today",
        "tomorrow": "tomorrow",
        "in_days": "in {n} days",
        "late_flag": " (late by {n} working day(s))",
        "soon_flag": " (due {when})",
        "behind_flag": " (you should be near {e}% by now)",
        "d_subject": "[Tempo] Your daily summary - {project}",
        "d_body": 'Hi {name},\n\nHere are your tasks in "{project}" on {date}:\n\n{lines}\n\n'
        "You finished {done} of {total} tasks.\nYour commitment points: {points} of 100.\n\nTempo",
        "d_line": "- {title}: progress {progress}%, due {due}{flags}",
        "w_subject": "[Tempo] Heads-up: your task is due {when} - {title}",
        "w_body": 'Hi {name},\n\nYour task "{title}" in "{project}" is due {when} ({due}).\n'
        "Your progress is {progress}%{behind}.\n\nIf something is blocking you, tell the manager now so they can help or split the work.\n\nTempo",
        "w_behind": ", and you should be near {e}% by now",
        "l_subject": "[Tempo] Late task - {title}",
        "l_body": 'Hi {name},\n\nYour task "{title}" in "{project}" was due on {due}. It is {n} working day(s) late at {progress}%.\n\n'
        "Tell the manager where you stand. The manager may review the task and decide to reassign it or take action under your work policy.\n\nTempo",
        "m_subject": "[Tempo] Daily summary - {project}",
        "m_body": 'Summary of "{project}" for {date}\n\nStatus: {status}\nOverall progress: {progress}%\n'
        "Planned finish: {planned} | Forecast now: {forecast}\n{deadline}{chance}\n"
        "Tasks: {done} done, {prog} in progress, {blocked} blocked, {todo} not started.\n{sections}\nTempo",
        "status": {
            "ok": "On track",
            "warn": "Warning: slipping or tight",
            "danger": "Danger: the deadline is at risk",
        },
        "m_deadline": "Client deadline: {d}\n",
        "m_chance": "Chance to finish on time: {c}%\n",
        "m_late": "\nLate tasks ({n}):\n{items}\n",
        "m_late_item": "- {title} ({owner}) is {d} working day(s) late{sugg}",
        "m_sugg": "; suggested: hand over to {name}",
        "m_soon": "\nTasks due within two days ({n}):\n{items}\n",
        "m_soon_item": "- {title} ({owner}) due {when}, progress {p}%",
        "m_over": "\nOver capacity: {names}\n",
        "m_pending": "\nSuggestions waiting for your approval on the Performance page: {n}\n",
        "c_subject": "[Tempo] Alert: the client deadline is at risk - {project}",
        "c_body": 'Client deadline for "{project}": {deadline}.\nForecast finish now: {forecast} ({n} working day(s) after the deadline).\n\n'
        "Check the What-if and Performance pages and hand over late work to close the gap.\n\nTempo",
        "cs_subject": "[Tempo] Alert: the client deadline is close - {project}",
        "cs_body": '{n} day(s) left until the client deadline ({deadline}) for "{project}", and overall progress is only {progress}%.\n\nTempo',
        "a_subject": "[Tempo] A task was assigned to you - {title}",
        "pri": {"High": "High", "Medium": "Medium", "Low": "Low"},
        "a_body": 'Hi {name},\n\nThe task "{title}" in "{project}" is now yours.\nPriority: {priority}. Due: {due}.{handover}\n\nTempo',
        "a_handover": "\nIt was handed over from {from_name} with a fresh due date, so you are not blamed for the earlier delay.",
        "p_subject": "[Tempo] Your commitment points changed",
        "p_body": 'Hi {name},\n\nThe manager approved a change of {points:+d} points for {why} on "{title}" (project "{project}").\nYour commitment points are now {total} of 100.\n\nTempo',
        "p_late": "lateness",
        "p_ontime": "finishing on time",
        "x_subject": "[Tempo] A deduction was recorded - {project}",
        "x_body": "Hi {name},\n\nThe manager {manager} recorded a deduction of {amount} {currency}{task}.\nManager's note: {note}\n\n"
        "This is a notice of the manager's decision. Please talk to them directly with any question.\n\nTempo",
        "x_task": ' for the task "{title}"',
        "x_nonote": "no note",
        "t_subject": "[Tempo] Test message",
        "t_body": "Your email settings work. This is a test message from Tempo.\n\nTempo",
        "v_subject": "[Tempo] Review approved - {title}",
        "v_body": 'Hi,\n\nThe manager approved the review of "{title}" in "{project}". Approved progress: {progress}%.\n\nTempo',
    },
}


def _when(S, left, lang="en"):
    if left <= 0:
        return S["today"]
    if left == 1:
        return S["tomorrow"]
    return S["in_days"].format(n=days_plain(left) if lang == "ar" else left)


def expected_progress(t, today, weekend):
    """Where the task should be today if work went exactly to plan (0 to 100)."""
    start = t.get("planned_start")
    if not start or today <= start:
        return 0
    elapsed = workdays_between(start, today - timedelta(days=1), weekend)
    return min(100, round(100 * elapsed / max(1, t["duration"])))


def _facts(t, today, weekend):
    left = (t["due"] - today).days
    exp = expected_progress(t, today, weekend)
    return {
        "left": left,
        "late": days_late(t["due"], today, weekend) if left < 0 else 0,
        "expected": exp,
        "behind": exp - t["progress"] >= 25,
    }


def member_messages(a, today, lang):
    S, pid, name = STR[lang], a["project"]["id"], a["project"]["name"]
    out = []
    for m in a["members"]:
        mine = [t for t in a["tasks"] if t["assignee_id"] == m["user_id"]]
        open_ = [t for t in mine if t["status"] not in INACTIVE]
        for t in open_:
            f = _facts(t, today, a["weekend"])
            behind = S["w_behind"].format(e=f["expected"]) if f["behind"] else ""
            if 0 <= f["left"] <= 2:
                when = _when(S, f["left"], lang)
                out.append(
                    {
                        "user_id": m["user_id"],
                        "kind": "deadline",
                        "key": f"due:{t['id']}:{t['due']}:{f['left']}",
                        "subject": S["w_subject"].format(title=t["title"], when=when),
                        "body": S["w_body"].format(
                            name=m["name"],
                            title=t["title"],
                            project=name,
                            when=when,
                            due=date_text(t["due"], lang),
                            progress=t["progress"],
                            behind=behind,
                        ),
                    }
                )
            elif f["late"]:
                out.append(
                    {
                        "user_id": m["user_id"],
                        "kind": "overdue",
                        "key": f"late:{t['id']}:{t['due']}",
                        "subject": S["l_subject"].format(title=t["title"]),
                        "body": S["l_body"].format(
                            name=m["name"],
                            title=t["title"],
                            project=name,
                            due=date_text(t["due"], lang),
                            n=days_work(f["late"]) if lang == "ar" else f["late"],
                            progress=t["progress"],
                        ),
                    }
                )
        if open_:
            lines = []
            for t in open_:
                f = _facts(t, today, a["weekend"])
                flags = (
                    S["late_flag"].format(n=days_work(f["late"]) if lang == "ar" else f["late"])
                    if f["late"]
                    else S["soon_flag"].format(when=_when(S, f["left"], lang))
                    if 0 <= f["left"] <= 2
                    else ""
                )
                if f["behind"]:
                    flags += S["behind_flag"].format(e=f["expected"])
                lines.append(
                    S["d_line"].format(
                        title=t["title"], progress=t["progress"], due=date_text(t["due"], lang), flags=flags
                    )
                )
            done = sum(1 for t in mine if t["status"] == COMPLETED)
            out.append(
                {
                    "user_id": m["user_id"],
                    "kind": "daily",
                    "key": f"daily:{pid}:{m['user_id']}:{today}",
                    "subject": S["d_subject"].format(project=name),
                    "body": S["d_body"].format(
                        name=m["name"],
                        project=name,
                        date=date_text(today, lang),
                        lines="\n".join(lines),
                        done=done,
                        total=len(mine),
                        points=a["scores"][m["user_id"]],
                    ),
                }
            )
    return out


def manager_messages(a, today, lang, pending_events=0):
    S, p = STR[lang], a["project"]
    pid, name, tasks = p["id"], p["name"], a["tasks"]

    def count(st):
        return sum(1 for t in tasks if t["status"] == st)

    late, soon = [], []
    for t in tasks:
        if t["status"] in INACTIVE or t["assignee_id"] is None:
            continue
        f = _facts(t, today, a["weekend"])
        if f["late"]:
            late.append((t, f["late"]))
        elif 0 <= f["left"] <= 2:
            soon.append((t, f["left"]))
    sections = ""
    if late:
        items = []
        for t, d in sorted(late, key=lambda x: -x[1])[:8]:
            best = rank_candidates(
                t, a["members"], a["skills"], a["loads"], a["limits"], a["scores"], exclude={t["assignee_id"]}
            )
            sugg = S["m_sugg"].format(name=best[0]["name"]) if best else ""
            items.append(
                S["m_late_item"].format(
                    title=t["title"],
                    owner=t["assignee_name"],
                    d=days_work(d) if lang == "ar" else d,
                    sugg=sugg,
                )
            )
        sections += S["m_late"].format(n=len(late), items="\n".join(items))
    if soon:
        sections += S["m_soon"].format(
            n=len(soon),
            items="\n".join(
                S["m_soon_item"].format(
                    title=t["title"], owner=t["assignee_name"], when=_when(S, left, lang), p=t["progress"]
                )
                for t, left in soon
            ),
        )
    if a["bottlenecks"]:
        sections += S["m_over"].format(names=", ".join(sorted({b["name"] for b in a["bottlenecks"]})))
    if pending_events:
        sections += S["m_pending"].format(n=pending_events)
    level = a["warning"]["level"]
    if late and level == "ok":
        level = "warn"  # overdue tasks mean the project is not simply "on track"
    deadline = date_or_none(p["deadline"])
    chance = a["mc"].get("on_time_chance")
    out = [
        {
            "user_id": "managers",
            "kind": "summary",
            "key": f"summary:{pid}:{today}",
            "subject": S["m_subject"].format(project=name),
            "body": S["m_body"].format(
                project=name,
                date=date_text(today, lang),
                status=S["status"][level],
                progress=a["progress"],
                planned=date_text(a["planned_finish"], lang),
                forecast=date_text(a["forecast_finish"], lang),
                deadline=S["m_deadline"].format(d=date_text(deadline, lang)) if deadline else "",
                chance=S["m_chance"].format(c=round(chance * 100)) if deadline and chance is not None else "",
                done=count(COMPLETED),
                prog=count(IN_PROGRESS),
                blocked=count(BLOCKED),
                todo=count(TO_DO),
                sections=sections,
            ),
        }
    ]
    if deadline and a["forecast_finish"] > deadline:
        n = workdays_between(deadline + timedelta(days=1), a["forecast_finish"], a["weekend"])
        out.append(
            {
                "user_id": "managers",
                "kind": "client_deadline",
                "key": f"client:{pid}:{a['forecast_finish']}",
                "subject": S["c_subject"].format(project=name),
                "body": S["c_body"].format(
                    project=name,
                    deadline=date_text(deadline, lang),
                    forecast=date_text(a["forecast_finish"], lang),
                    n=days_work(n) if lang == "ar" else n,
                ),
            }
        )
    elif deadline and 0 <= (deadline - today).days <= 3 and a["progress"] < 100:
        out.append(
            {
                "user_id": "managers",
                "kind": "client_deadline",
                "key": f"clientsoon:{pid}:{today}",
                "subject": S["cs_subject"].format(project=name),
                "body": S["cs_body"].format(
                    project=name,
                    deadline=date_text(deadline, lang),
                    n=days_plain((deadline - today).days) if lang == "ar" else (deadline - today).days,
                    progress=a["progress"],
                ),
            }
        )
    return out


def date_or_none(text):
    from datetime import date

    return date.fromisoformat(text) if text else None


def assignment(lang, name, project, title, priority, due, from_name=None):
    S = STR[lang]
    handover = S["a_handover"].format(from_name=from_name) if from_name else ""
    return (
        S["a_subject"].format(title=title),
        S["a_body"].format(
            name=name,
            title=title,
            project=project,
            priority=S["pri"].get(priority, priority),
            due=date_text(due, lang),
            handover=handover,
        ),
    )


def points_change(lang, name, project, title, points, total, kind):
    S = STR[lang]
    return (
        S["p_subject"],
        S["p_body"].format(
            name=name,
            project=project,
            title=title,
            points=points,
            total=total,
            why=S["p_late"] if kind == "late" else S["p_ontime"],
        ),
    )


def deduction(lang, name, project, manager, amount, currency, note, task_title=None):
    S = STR[lang]
    task = S["x_task"].format(title=task_title) if task_title else ""
    return (
        S["x_subject"].format(project=project),
        S["x_body"].format(
            name=name,
            manager=manager,
            amount=f"{amount:g}",
            currency=currency,
            task=task,
            note=note or S["x_nonote"],
        ),
    )


def test_message(lang):
    return STR[lang]["t_subject"], STR[lang]["t_body"]


def review_approved(lang, project, title, progress):
    S = STR[lang]
    return S["v_subject"].format(title=title), S["v_body"].format(
        project=project, title=title, progress=progress
    )
