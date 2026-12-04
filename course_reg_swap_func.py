# notes
# print(f"print text: {print the result of the code inside this bracket}"). f=format string. eg: x=1 print(f"print text: {x+1}") will print "print text: 2" 
DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri") 

# Global data 
# courses[code] = {"name": str, "sections": {sid: {type, day, start, end, enrolled: []}}}
# students[sid] = {"name": str, "enrolled": {course: [section_ids]}}
courses = {} # hash table: course code -> course detail
students = {} # hash table: student id -> student detail
swaps = []       # list of dict {id, sid, course, offer, want, matched}
messages = []    # list of dict {author, course, text}
next_swap_id = 1 # next number given to a new swap request


def ask(msg): # get input return .strip() to remove whitespace (for clean input)
    return input(msg).strip()


def overlaps(a, b): # check if two time slots overlap.
    # same day and the two time ranges cross each other
    return a[0] == b[0] and a[1] < b[2] and b[1] < a[2]    # a/b = (day, start, end)


def slot_of(sec): # turn a section dict into (day, start, end) for overlap check
    return (sec["day"], sec["start"], sec["end"])


def slot_str(sec): # turn a section dict into text like "Mon 09:00 ~ 11:00"
    return f"{sec['day']} {sec['start']:02d}:00 ~ {sec['end']:02d}:00" # :02d keeps hour as 2 digits


def seed_data(): # load sample courses and students when program starts
    global courses, students, swaps, messages, next_swap_id # allow rewrite of the global stores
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
    for code, (name, secs) in data.items(): # loop each course in sample data
        courses[code] = {"name": name, "sections": {}} # create course with empty section dict
        for sid, typ, day, start, end in secs: # loop each lecture / tutorial of that course
            courses[code]["sections"][sid] = {
                "type": typ, "day": day, "start": start, "end": end, "enrolled": [],
            } # store one section. enrolled list starts empty

    students = { # sample students. enrolled starts empty
        "001": {"name": "Alice Chan", "enrolled": {}},
        "002": {"name": "Bob Wong", "enrolled": {}},
        "003": {"name": "Carol Li", "enrolled": {}},
    }
    put_enrol("001", "COMP1080", ["L01", "T01"]) # Alice already holds lecture L01 and tutorial T01
    put_enrol("002", "COMP1080", ["L02", "T02"]) # Bob holds the other COMP1080 sessions (for swap demo)
    put_enrol("003", "MATH1001", ["L01", "T01"]) # Carol holds MATH1001


def put_enrol(sid, course, sections): # put student into sections without checking time (sample data only)
    students[sid]["enrolled"][course] = list(sections) # save which sections this student holds
    for sec in sections: # also record the student inside each section
        courses[course]["sections"][sec]["enrolled"].append(sid)


def held(sid, course): # return the section ids this student already holds for one course
    return list(students[sid]["enrolled"].get(course, [])) # [] if the student has not taken that course


def registered(sid): # return course codes this student already registered
    return list(students[sid]["enrolled"].keys())


def unregistered(sid): # return course codes this student has not registered yet
    have = set(registered(sid)) # set is used so "is this course already taken?" is a fast check
    return [c for c in courses if c not in have] # keep a course only when the student does not have it


def student_slots(sid): # collect every class time currently on this student's timetable
    out = []
    for course, secs in students[sid]["enrolled"].items(): # loop each registered course
        for sec in secs: # loop each section of that course
            s = courses[course]["sections"][sec] # get day / start / end of that section
            out.append((course, sec, s["day"], s["start"], s["end"])) # one record per class
    return out


def show_timetable(sid, mark="", highlight=None): # print weekly grid. mark (+ or -) is added on highlight courses
    if sid not in students: # invalid student id
        print(f"Error: student '{sid}' not found.")
        return
    cells = {} # key (day, hour) -> text shown in that timetable cell
    for course, _sec, day, start, end in student_slots(sid): # _sec is unused here, only time is needed
        tag = mark if (highlight is None or course in highlight) else "" # add + / - only on chosen courses
        label = f"{course}{tag}"
        for h in range(start, end): # one class can cover more than one hour row
            cells[(day, h)] = label

    print("\nCourse timetable")
    print("       " + "".join(f"{d:<12}" for d in DAYS)) # header: Mon Tue Wed Thu Fri, each 12 chars wide
    for hour in range(9, 20): # rows from 09:00 to 19:00
        row = f"{hour:02d}:00  "
        for day in DAYS:
            row += f"{cells.get((day, hour), ''):<12}" # blank string if no class at that day and hour
        print(row.rstrip()) # rstrip removes trailing spaces on an empty row
    if not students[sid]["enrolled"]: # student has zero courses
        print("(no courses registered yet)")


def show_sections(course, only=None, exclude=None, title=""): # print lecture / tutorial list of one course
    print(f"\n{title}" if title else f"\n{course}") # use title if given, otherwise print the course code
    secs = courses[course]["sections"]
    lect, tut = [], [] # split section ids into two lists
    for sid, s in secs.items():
        if only is not None and sid not in only: # skip sections that are not in the allowed list
            continue
        if exclude is not None and sid in exclude: # skip sections the caller wants hidden
            continue
        (lect if s["type"] == "Lecture" else tut).append(sid) # Lecture goes to lect, anything else to tut
    if lect:
        print("  [Lecture — pick 1]")
        for sid in lect:
            s = secs[sid]
            print(f"    {sid}  ({slot_str(s)})  [{len(s['enrolled'])}/40]") # show time and how many seats are taken
    if tut:
        print("  [Tutorial — pick 1]")
        for sid in tut:
            s = secs[sid]
            print(f"    {sid}  ({slot_str(s)})  [{len(s['enrolled'])}/40]")


def register_course(sid, course, sections): # add exactly 1 lecture + 1 tutorial. return (status, message)
    if not sections: # blank input means user skips this course
        return "skip", "Skipped."
    if course not in courses or sid not in students: # invalid course code or student id
        return "error", "Error: invalid student/course."

    secs = courses[course]["sections"]
    lect, tut = [], []
    for s in sections: # check every section id the user typed
        s = s.upper() # section id is stored in uppercase, eg L01
        if s not in secs: # that section does not belong to this course
            return "error", f"Error: section '{s}' not found."
        if secs[s]["type"] == "Lecture":
            lect.append(s)
        else:
            tut.append(s)

    if len(lect) != 1 or len(tut) != 1: # rule: one lecture and one tutorial only
        return "error", "Need exactly 1 Lecture and 1 Tutorial (e.g. L01 T01)."

    pick = [lect[0], tut[0]] # the two sections that will be saved
    if course in students[sid]["enrolled"]: # student already has this course
        return "error", f"Already registered for {course}."

    my_slots = [(d, a, b) for _c, _s, d, a, b in student_slots(sid)] # times already on the timetable
    for s in pick:
        if len(secs[s]["enrolled"]) >= 40: # section capacity is 40
            return "error", f"Error: {course} {s} is full."
        new = slot_of(secs[s])
        for old in my_slots: # compare new class with every class the student already has
            if overlaps(old, new):
                return "error", f"Time collapse with existing class for {s}."
    if overlaps(slot_of(secs[pick[0]]), slot_of(secs[pick[1]])): # the two new sections clash with each other
        return "error", "Selected Lecture and Tutorial overlap."

    students[sid]["enrolled"][course] = pick # save sections on the student
    for s in pick:
        secs[s]["enrolled"].append(sid) # also add student into each section's name list
    return "ok", f"Registered {course}: {pick[0]}, {pick[1]}"


def drop_course(sid, course): # remove the whole course (lecture and tutorial together)
    if course not in students[sid]["enrolled"]: # cannot drop a course the student does not have
        return "error", f"Not enrolled in {course}."
    for s in students[sid]["enrolled"][course]: # remove student from every section of this course
        enrolled = courses[course]["sections"][s]["enrolled"]
        if sid in enrolled:
            enrolled.remove(sid)
    del students[sid]["enrolled"][course] # delete the course key from the student
    return "ok", f"Dropped {course}."


def request_swap(sid, course, offer, want): # offer = section student holds, want = section student asks for
    global next_swap_id # need global because this function changes the counter
    if offer == want: # swapping a section with itself is useless
        return "Error: same section."
    if course not in students[sid]["enrolled"]:
        return "Error: not enrolled."
    if offer not in students[sid]["enrolled"][course]: # student must really hold the offer section
        return "Error: you do not hold that offer section."

    match = None
    for req in swaps: # scan the waiting list for the opposite request
        if (
            not req["matched"] # still waiting
            and req["course"] == course
            and req["offer"] == want # they hold the section I want
            and req["want"] == offer # they want the section I hold
            and req["sid"] != sid # not my own old request
        ):
            match = req
            break

    new = { # always store this request, matched or not
        "id": next_swap_id, "sid": sid, "course": course,
        "offer": offer, "want": want, "matched": False,
    }
    next_swap_id += 1
    swaps.append(new) # add into the swap list

    if match is None: # nobody wants the reverse swap yet
        return f"No match. Request #{new['id']} waiting."

    other = match["sid"] # the other student's id
    a_list = students[sid]["enrolled"][course]
    b_list = students[other]["enrolled"][course]
    a_list[a_list.index(offer)] = want # I give offer and receive want
    b_list[b_list.index(want)] = offer # they give want and receive offer

    ca = courses[course]["sections"][offer]["enrolled"] # name list of the section I used to hold
    cb = courses[course]["sections"][want]["enrolled"] # name list of the section I want
    ca.remove(sid)
    cb.remove(other)
    cb.append(sid) # I move into the wanted section
    ca.append(other) # they move into my old section

    new["matched"] = True
    match["matched"] = True
    return f"Match! Swapped with {other}: {offer} <-> {want}"


def print_courses(codes, title): # print a title and each course code with its name
    print(f"\n=== {title} ===")
    for c in codes:
        print(f"  {c} — {courses[c]['name']}")


def ui_reg_drop(): # menu 1: keep asking courses until list is empty or user escapes
    print("Register (+) or drop (-). At course code, type 0 / q / done to go back.")
    sid = ask("Student ID: ")
    if sid not in students: # stop if id is not in the student dict
        print("Error: student not found.")
        return

    mode = ask("Register or Drop? (+ / -): ").lower() #select reg/drop, return to front page if invalid input
    if mode in ("+", "reg", "r", "register"): # add mode
        is_add = True
        mark = "+" # timetable shows course+ for courses added in this visit
        remaining = unregistered(sid) #get unreg course 
        print_courses(remaining, "Unregistered courses (ADD)") #print unregistered courses
        print("Rule: 1 Lecture + 1 Tutorial (e.g. L01 T01). Blank = skip. 0 = exit.")
    elif mode in ("-", "drop", "d"): # drop mode
        is_add = False
        mark = "-" # timetable shows course- on courses that can still be dropped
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

    highlighted = [] # courses successfully added in this visit (they keep the + mark)
    while remaining: # repeat until every listed course is handled, or user escapes
        print(f"\nRemaining: {', '.join(remaining)}") # show course codes still left
        hl = highlighted if is_add else remaining # add: mark new courses; drop: mark courses not dropped yet
        show_timetable(sid, mark=mark, highlight=hl)

        code = ask("Course code (0/q/done = exit): ").upper()
        if code in ("0", "Q", "DONE", "EXIT", "ESC"): # escape back to main menu
            print("Escaped. Back to main.")
            break
        if code not in remaining: # user typed a course that is not in this list
            print("Not in remaining list.")
            continue

        if is_add:
            show_sections(code, title=f"add {code}") # show all sessions of that course
            raw = ask(f"Sections for {code} (e.g. L01 T01): ")
            if raw.upper() in ("0", "Q", "DONE"): # cancel this course and ask again
                continue
            sections = raw.replace(",", " ").split() # allow "L01 T01" or "L01,T01"
            status, msg = register_course(sid, code, sections)
            print(msg)
            if status == "error": # keep this course in remaining so user can retry
                continue
            if status == "ok":
                highlighted.append(code) # this course will show + on later timetables
            remaining.remove(code) # ok or skip both finish this course
        else:
            show_sections(code, only=held(sid, code), title=f"drop {code}") # show only sessions this student holds
            status, msg = drop_course(sid, code) # drop does not ask for a session
            print(msg)
            if status == "error":
                continue
            remaining.remove(code)
    else:
        # this else runs only when the while loop ends because remaining became empty
        print("\nAll done. Back to main.")

    show_timetable( # show the latest timetable before returning
        sid,
        mark=mark if is_add else "",
        highlight=highlighted if is_add else None,
    )


def ui_swap(): # menu 2: user picks a course and the session they want. offer is found automatically
    print("Swap uses the session you already hold. You only type the session you want.")
    sid = ask("Student ID: ")
    if sid not in students:
        print("Error: student not found.")
        return
    show_timetable(sid) # show current timetable first
    regs = registered(sid) # only courses this student can swap
    if not regs:
        print("No registered courses.")
        return
    print_courses(regs, "Your courses")

    code = ask("Course to swap: ").upper()
    if code not in regs: # cannot swap a course the student does not hold
        print("Not registered in that course.")
        return

    held_secs = held(sid, code) # sections this student currently has, eg ["L01", "T01"]
    print(f"You hold: {', '.join(held_secs)}")
    for s in held_secs: # print type and time of each held section
        sec = courses[code]["sections"][s]
        print(f"  {s} ({sec['type']}) {slot_str(sec)}")

    show_sections(code, exclude=held_secs, title=f"want {code}") # hide sections the student already has
    want = ask("Session you WANT: ").upper()
    if want not in courses[code]["sections"]:
        print("Invalid section.")
        return
    if want in held_secs: # wanting a section you already have is not a swap
        print("You already hold that.")
        return

    want_type = courses[code]["sections"][want]["type"] # Lecture or Tutorial
    offer = None
    for s in held_secs: # offer must be the held section of the same type
        if courses[code]["sections"][s]["type"] == want_type:
            offer = s
            break
    if not offer: # eg user wants a lecture but holds no lecture
        print("No held session of that type to offer.")
        return

    print(f"Offer {offer} --> want {want}") # show the auto-picked offer before swapping
    print(request_swap(sid, code, offer, want))
    if ask("List swap requests? (y/n): ").lower().startswith("y"): # optional: print the swap list
        for r in swaps:
            st = "MATCHED" if r["matched"] else "PENDING" # matched request vs still waiting
            print(f"  #{r['id']}|{st} {r['sid']}: {r['course']} {r['offer']} -> {r['want']}")


def ui_discuss(): # menu 4: post or view course messages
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
        rows = messages # start from the full message list
        if code: # user typed a course, so filter
            rows = [m for m in messages if m["course"] == code] # (from COMP2090) build a temp list to store if course code in message == code of user input.
        if not rows: # empty list: nothing to print
            print("(no messages)")
        for m in rows: #print all message store in row 
            name = students.get(m["author"], {}).get("name", m["author"]) # obtain SID, name. if id missing, print the id itself
            print(f"  [{m['course']}] {name}: {m['text']}") # print message in format "[course] name: text"


def ui_admin(): 
    print("Admin menu. Password is admin. a = students, b = new student, c = new course.")
    if ask("Admin password: ") != "admin": # check password
        print("Wrong password.")
        return
    sub = ask("a) List students  b) New student  c) Add course : ").lower()
    if sub == "a": # list students
        for sid, st in students.items(): # sid = student id, st = that student's dict
            print(f"  {sid} ({st['name']}) — {list(st['enrolled'].keys())}") # show id, name, and course codes
        sid = ask("Show timetable (blank=skip): ")
        if sid: # blank = skip the timetable
            show_timetable(sid)
    elif sub == "b": # add new student
        sid = ask("New student ID: ")
        name = ask("Name: ")
        if not sid or not name or sid in students: #no sid, no name, already exist student
            print("Error.")
            return
        students[sid] = {"name": name, "enrolled": {}} # new student starts with no courses
        print(f"Added {sid}.")
    elif sub == "c": # add new course
        code = ask("Course code: ").upper() # input course code and name, check if code exists
        name = ask("Course name: ")
        if not code or code in courses: # empty code, or this course code is already used
            print("Error.")
            return
        sections = {} # input section id, type, day, start and end hour. check if day is valid and start/end hour is integer
        print("Enter sections (blank id to finish). Need Lecture + Tutorial.")
        while True: # keep asking sections until user leaves the id blank
            sid = ask("  Section id: ").upper() #turn input to UPPERCASE as uni course are uppercase
            if not sid: # blank section id means finish entering sections
                break
            typ = ask("  Type (Lecture/Tutorial): ") or "Lecture" # blank type defaults to Lecture
            day = ask("  Day: (MON-FRI)")
            if day not in DAYS: # check valid day
                print("  Bad day.")
                continue
            try: #check valid time
                start = int(ask("  Start hour: "))
                end = int(ask("  End hour: "))
            except ValueError: # int() fails when the user types letters
                print("  Bad hour.")
                continue
            sections[sid] = { # one section dict, same shape as the sample sections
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
    while True: # stay in the menu until the user chooses 0
        print( # print main menu 
            "\n1. Register / Drop\n2. Swap\n3. Show timetable\n"
            "4. Discussion\n5. Admin (pwd)\n0. Exit"
        )
        choice = ask("Select: ") 
        if choice == "0": # escape function
            print("Goodbye.")
            break
        elif choice == "1":
            ui_reg_drop() # reg/drop
        elif choice == "2":
            ui_swap() # swap
        elif choice == "3":
            print("Show one student's timetable. Example ID: S001")
            show_timetable(ask("Student ID: ")) # show timetable
        elif choice == "4":
            ui_discuss() # discussion
        elif choice == "5":
            ui_admin() # admin function
        else:
            print("Choose 0–5.") # keep loop for invalid input
 

if __name__ == "__main__": # learn from COMP2090. run main only when this file is started directly
    main()
