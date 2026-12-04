# notes
# print(f"print text: {print the result of the code inside this bracket}"). f=format string. eg: x=1 print(f"print text: {x+1}") will print "print text: 2" 
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")

# Global data 
# courses[code] = {"name": str, "sections": {sid: {type, day, start, end, enrolled: []}}}
# students[sid] = {"name": str, "enrolled": {course: [section_ids]}}
courses = {}
students = {}
swaps = []       # list of dict {id, sid, course, offer, want, matched}
messages = []    # list of dict {author, course, text}
next_swap_id = 1


def ask(msg): # get input return .strip() to remove whitespace (for clean input)
    return input(msg).strip()


def overlaps(a, b): # check if two time slots overlap.
    return a[0] == b[0] and a[1] < b[2] and b[1] < a[2]    # a/b = (day, start, end)


def slot_of(sec): # return the time slot of a section as (day, start, end)
    return (sec["day"], sec["start"], sec["end"])


def slot_str(sec): # return the time slot of a section as (day, start, end)
    return f"{sec['day']} {sec['start']:02d}:00 ~ {sec['end']:02d}:00"


def seed_data(): #preserve data 
    global courses, students, swaps, messages, next_swap_id
    courses = {} # store course
    students = {} # store student
    swaps = [] # store swap request
    messages = [] # store discussion messages
    next_swap_id = 1 
    data = {
        "COMP1080": ("Software Engineering Fundamentals", [
            ("L01", "Lecture", "Mon", 9, 11),
            ("L02", "Lecture", "Tue", 14, 16),
            ("T01", "Tutorial", "Wed", 10, 11),
            ("T02", "Tutorial", "Thu", 15, 16),
        ]),
        "COMP1011": ("Programming Fundamentals", [
            ("L01", "Lecture", "Mon", 11, 13),
            ("L02", "Lecture", "Wed", 9, 11),
            ("T01", "Tutorial", "Tue", 10, 11),
            ("T02", "Tutorial", "Fri", 14, 15),
        ]),
        "MATH1001": ("Calculus I", [
            ("L01", "Lecture", "Tue", 9, 11),
            ("L02", "Lecture", "Thu", 9, 11),
            ("T01", "Tutorial", "Wed", 14, 15),
            ("T02", "Tutorial", "Fri", 10, 11),
        ]),
        "ENGL1001": ("University English", [
            ("L01", "Lecture", "Mon", 14, 16),
            ("L02", "Lecture", "Wed", 14, 16),
            ("T01", "Tutorial", "Thu", 11, 12),
            ("T02", "Tutorial", "Fri", 11, 12),
        ]),
    }
    for code, (name, secs) in data.items(): # loop 
        courses[code] = {"name": name, "sections": {}}
        for sid, typ, day, start, end in secs:
            courses[code]["sections"][sid] = {
                "type": typ, "day": day, "start": start, "end": end, "enrolled": [],
            }

    students = {
        "001": {"name": "Alice Chan", "enrolled": {}},
        "002": {"name": "Bob Wong", "enrolled": {}},
        "003": {"name": "Carol Li", "enrolled": {}},
    }
    put_enrol("001", "COMP1080", ["L01", "T01"])
    put_enrol("002", "COMP1080", ["L02", "T02"])
    put_enrol("003", "MATH1001", ["L01", "T01"])


def put_enrol(sid, course, sections):
    students[sid]["enrolled"][course] = list(sections)
    for sec in sections:
        courses[course]["sections"][sec]["enrolled"].append(sid)


def held(sid, course):
    return list(students[sid]["enrolled"].get(course, []))


def registered(sid):
    return list(students[sid]["enrolled"].keys())


def unregistered(sid):
    have = set(registered(sid))
    return [c for c in courses if c not in have]


def student_slots(sid):
    out = []
    for course, secs in students[sid]["enrolled"].items():
        for sec in secs:
            s = courses[course]["sections"][sec]
            out.append((course, sec, s["day"], s["start"], s["end"]))
    return out


def show_timetable(sid, mark="", highlight=None):
    if sid not in students:
        print(f"Error: student '{sid}' not found.")
        return
    cells = {}
    for course, _sec, day, start, end in student_slots(sid):
        tag = mark if (highlight is None or course in highlight) else ""
        label = f"{course}{tag}"
        for h in range(start, end):
            cells[(day, h)] = label

    print("\nCourse timetable")
    print("       " + "".join(f"{d:<12}" for d in DAYS))
    for hour in range(9, 20):
        row = f"{hour:02d}:00  "
        for day in DAYS:
            row += f"{cells.get((day, hour), ''):<12}"
        print(row.rstrip())
    if not students[sid]["enrolled"]:
        print("(no courses registered yet)")


def show_sections(course, only=None, exclude=None, title=""):
    print(f"\n{title}" if title else f"\n{course}")
    secs = courses[course]["sections"]
    lect, tut = [], []
    for sid, s in secs.items():
        if only is not None and sid not in only:
            continue
        if exclude is not None and sid in exclude:
            continue
        (lect if s["type"] == "Lecture" else tut).append(sid)
    if lect:
        print("  [Lecture — pick 1]")
        for sid in lect:
            s = secs[sid]
            print(f"    {sid}  ({slot_str(s)})  [{len(s['enrolled'])}/40]")
    if tut:
        print("  [Tutorial — pick 1]")
        for sid in tut:
            s = secs[sid]
            print(f"    {sid}  ({slot_str(s)})  [{len(s['enrolled'])}/40]")


def register_course(sid, course, sections):
    if not sections:
        return "skip", "Skipped."
    if course not in courses or sid not in students:
        return "error", "Error: invalid student/course."

    secs = courses[course]["sections"]
    lect, tut = [], []
    for s in sections:
        s = s.upper()
        if s not in secs:
            return "error", f"Error: section '{s}' not found."
        if secs[s]["type"] == "Lecture":
            lect.append(s)
        else:
            tut.append(s)

    if len(lect) != 1 or len(tut) != 1:
        return "error", "Need exactly 1 Lecture and 1 Tutorial (e.g. L01 T01)."

    pick = [lect[0], tut[0]]
    if course in students[sid]["enrolled"]:
        return "error", f"Already registered for {course}."

    my_slots = [(d, a, b) for _c, _s, d, a, b in student_slots(sid)]
    for s in pick:
        if len(secs[s]["enrolled"]) >= 40:
            return "error", f"Error: {course} {s} is full."
        new = slot_of(secs[s])
        for old in my_slots:
            if overlaps(old, new):
                return "error", f"Time collapse with existing class for {s}."
    if overlaps(slot_of(secs[pick[0]]), slot_of(secs[pick[1]])):
        return "error", "Selected Lecture and Tutorial overlap."

    students[sid]["enrolled"][course] = pick
    for s in pick:
        secs[s]["enrolled"].append(sid)
    return "ok", f"Registered {course}: {pick[0]}, {pick[1]}"


def drop_course(sid, course):
    if course not in students[sid]["enrolled"]:
        return "error", f"Not enrolled in {course}."
    for s in students[sid]["enrolled"][course]:
        enrolled = courses[course]["sections"][s]["enrolled"]
        if sid in enrolled:
            enrolled.remove(sid)
    del students[sid]["enrolled"][course]
    return "ok", f"Dropped {course}."


def request_swap(sid, course, offer, want):
    global next_swap_id
    if offer == want:
        return "Error: same section."
    if course not in students[sid]["enrolled"]:
        return "Error: not enrolled."
    if offer not in students[sid]["enrolled"][course]:
        return "Error: you do not hold that offer section."

    match = None
    for req in swaps:
        if (
            not req["matched"]
            and req["course"] == course
            and req["offer"] == want
            and req["want"] == offer
            and req["sid"] != sid
        ):
            match = req
            break

    new = {
        "id": next_swap_id, "sid": sid, "course": course,
        "offer": offer, "want": want, "matched": False,
    }
    next_swap_id += 1
    swaps.append(new)

    if match is None:
        return f"No match. Request #{new['id']} waiting."

    other = match["sid"]
    a_list = students[sid]["enrolled"][course]
    b_list = students[other]["enrolled"][course]
    a_list[a_list.index(offer)] = want
    b_list[b_list.index(want)] = offer

    ca = courses[course]["sections"][offer]["enrolled"]
    cb = courses[course]["sections"][want]["enrolled"]
    ca.remove(sid)
    cb.remove(other)
    cb.append(sid)
    ca.append(other)

    new["matched"] = True
    match["matched"] = True
    return f"Match! Swapped with {other}: {offer} <-> {want}"


def print_courses(codes, title):
    print(f"\n=== {title} ===")
    for c in codes:
        print(f"  {c} — {courses[c]['name']}")


def ui_reg_drop():
    print("Register (+) or drop (-). At course code, type 0 / q / done to go back.")
    sid = ask("Student ID: ")
    if sid not in students:
        print("Error: student not found.")
        return

    mode = ask("Register or Drop? (+ / -): ").lower() #select reg/drop, return to front page if invalid input
    if mode in ("+", "reg", "r", "register"):
        is_add = True
        mark = "+"
        remaining = unregistered(sid) #get unreg course 
        print_courses(remaining, "Unregistered courses (ADD)") #print unregistered courses
        print("Rule: 1 Lecture + 1 Tutorial (e.g. L01 T01). Blank = skip. 0 = exit.")
    elif mode in ("-", "drop", "d"):
        is_add = False
        mark = "-"
        remaining = registered(sid) #get reg course
        print_courses(remaining, "Registered courses (DROP)")
        print("Enter course code to drop whole course. 0 = exit.")
    else:
        print("Use + or -")
        return

    if not remaining: #case for no course
        print("No courses available.")
        show_timetable(sid)
        return

    highlighted = [] 
    while remaining:
        print(f"\nRemaining: {', '.join(remaining)}")
        hl = highlighted if is_add else remaining
        show_timetable(sid, mark=mark, highlight=hl)

        code = ask("Course code (0/q/done = exit): ").upper()
        if code in ("0", "Q", "DONE", "EXIT", "ESC"):
            print("Escaped. Back to main.")
            break
        if code not in remaining:
            print("Not in remaining list.")
            continue

        if is_add:
            show_sections(code, title=f"add {code}")
            raw = ask(f"Sections for {code} (e.g. L01 T01): ")
            if raw.upper() in ("0", "Q", "DONE"):
                continue
            sections = raw.replace(",", " ").split()
            status, msg = register_course(sid, code, sections)
            print(msg)
            if status == "error":
                continue
            if status == "ok":
                highlighted.append(code)
            remaining.remove(code)
        else:
            show_sections(code, only=held(sid, code), title=f"drop {code}")
            status, msg = drop_course(sid, code)
            print(msg)
            if status == "error":
                continue
            remaining.remove(code)
    else:
        print("\nAll done. Back to main.")

    show_timetable(
        sid,
        mark=mark if is_add else "",
        highlight=highlighted if is_add else None,
    )


def ui_swap():
    print("Swap uses the session you already hold. You only type the session you want.")
    sid = ask("Student ID: ")
    if sid not in students:
        print("Error: student not found.")
        return
    show_timetable(sid)
    regs = registered(sid)
    if not regs:
        print("No registered courses.")
        return
    print_courses(regs, "Your courses")

    code = ask("Course to swap: ").upper()
    if code not in regs:
        print("Not registered in that course.")
        return

    held_secs = held(sid, code)
    print(f"You hold: {', '.join(held_secs)}")
    for s in held_secs:
        sec = courses[code]["sections"][s]
        print(f"  {s} ({sec['type']}) {slot_str(sec)}")

    show_sections(code, exclude=held_secs, title=f"want {code}")
    want = ask("Session you WANT: ").upper()
    if want not in courses[code]["sections"]:
        print("Invalid section.")
        return
    if want in held_secs:
        print("You already hold that.")
        return

    want_type = courses[code]["sections"][want]["type"]
    offer = None
    for s in held_secs:
        if courses[code]["sections"][s]["type"] == want_type:
            offer = s
            break
    if not offer:
        print("No held session of that type to offer.")
        return

    print(f"Offer {offer} --> want {want}")
    print(request_swap(sid, code, offer, want))
    if ask("List swap requests? (y/n): ").lower().startswith("y"):
        for r in swaps:
            st = "MATCHED" if r["matched"] else "PENDING"
            print(f"  #{r['id']}|{st} {r['sid']}: {r['course']} {r['offer']} -> {r['want']}")


def ui_discuss():
    print("a = post a message for a course. b = view messages.")
    sub = ask("a) Post  b) View : ").lower() # use lower to keep input clean
    if sub == "a":
        sid = ask("Student ID: ")
        code = ask("Course: ").upper()
        text = ask("Message: ")
        if sid not in students or code not in courses or not text: # invalid case : not exist student/course or no text input
            print("Error: invalid input.")
            return
        messages.append({"author": sid, "course": code, "text": text}) # add message to list
        print("Posted.")
    elif sub == "b":
        print("Leave the course blank to show every message, or type a code such as COMP1080.")
        code = ask("Filter course (blank=all): ").upper() # get course code 
        rows = messages
        if code:
            rows = [m for m in messages if m["course"] == code] # (from COMP2090) build a temp list to store if course code in message == code of user input.
        if not rows:
            print("(no messages)")
        for m in rows: #print all message store in row 
            name = students.get(m["author"], {}).get("name", m["author"]) # obtain SID, name           
            print(f"  [{m['course']}] {name}: {m['text']}") # print message in format "[course] name: text"


def ui_admin(): 
    if ask("Admin password: ") != "admin": # check password
        print("Wrong password.")
        return
    sub = ask("a) List students  b) New student  c) Add course : ").lower()
    if sub == "a": # list students
        for sid, st in students.items():
            print(f"  {sid} ({st['name']}) — {list(st['enrolled'].keys())}")
        sid = ask("Show timetable (blank=skip): ")
        if sid:
            show_timetable(sid)
    elif sub == "b": # add new student
        sid = ask("New student ID: ")
        name = ask("Name: ")
        if not sid or not name or sid in students: #no sid, no name, already exist student
            print("Error.")
            return
        students[sid] = {"name": name, "enrolled": {}}
        print(f"Added {sid}.")
    elif sub == "c": # add new course
        code = ask("Course code: ").upper() # input course code and name, check if code exists
        name = ask("Course name: ")
        if not code or code in courses:
            print("Error.")
            return
        sections = {} # input section id, type, day, start and end hour. check if day is valid and start/end hour is integer
        print("Enter sections (blank id to finish). Need Lecture + Tutorial.")
        while True:
            sid = ask("  Section id: ").upper() #turn input to UPPERCASE as uni course are uppercase
            if not sid:
                break
            typ = ask("  Type (Lecture/Tutorial): ") or "Lecture" 
            day = ask("  Day: (MON-FRI)")
            if day not in DAYS: # check valid day
                print("  Bad day.")
                continue
            try: #check valid time
                start = int(ask("  Start hour: "))
                end = int(ask("  End hour: "))
            except ValueError:
                print("  Bad hour.")
                continue
            sections[sid] = {
                "type": typ, "day": day, "start": start, "end": end, "enrolled": [],
            }
        if not sections: # if no section is added, print "No sections."
            print("No sections.")
            return
        courses[code] = {"name": name, "sections": sections} # store course into a dictionary
        print(f"Added {code}.")


def main(): 
    seed_data() # get sample data
    print("Welcome to the Auto Reg / Swap Course System.")
    print("Demo students: S001 Alice Chan, S002 Bob Wong, S003 Carol Li")
    print("Tip: Alice holds COMP1080 L01 and T01. Bob holds L02 and T02.")
    while True:
        print( # print main menu 
            "\n1. Register / Drop\n2. Swap\n3. Show timetable\n"
            "4. Discussion\n5. Admin (pwd)\n0. Exit"
        )
        choice = ask("Select: ") 
        if choice == "0": # escape function
            print("Goodbye.")
            break
        elif choice == "1":
            ui_reg_drop() # reg/drop (line 260)
        elif choice == "2":
            ui_swap() # swap (line 330)
        elif choice == "3":
            print("Show one student's timetable. Example ID: S001")
            show_timetable(ask("Student ID: ")) # show timetable (line 370)
        elif choice == "4":
            ui_discuss() # discussion (line 400)
        elif choice == "5":
            ui_admin() # admin function (line 430)
        else:
            print("Choose 0–5.") # keep loop for invalid input
 

if __name__ == "__main__": # learn from COMP2090 
    main()
