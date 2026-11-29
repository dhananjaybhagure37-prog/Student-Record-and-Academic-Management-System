# Algorithms — Assignment 6615

## Algorithm 1: Safe JSON Load with Corruption Backup
**Input:** `file_path` (path to JSON file)  
**Output:** Dictionary `{metadata, students}`

1. Ensure the parent directory exists; if `file_path` does not exist, create it with default metadata and an empty `students` list.
2. Open `file_path` in UTF-8 read mode inside a `try` block and parse via `json.load`.
3. If `json.JSONDecodeError` occurs:
   - Generate a timestamp string `YYYYMMDD_HHMMSS`.
   - Copy the corrupted file to `<name>.corrupted_<timestamp>.bak`.
   - Raise a descriptive `ValueError`.
4. Verify the loaded root object is a `dict` containing a `list` under `"students"`; otherwise raise `ValueError`.
5. Return `{"metadata": metadata, "students": students}`.

---

## Algorithm 2: Create Student Record (with Duplicate Prevention)
**Input:** `students` list, `student_data` dictionary  
**Output:** Validated, stored student dictionary

1. Validate all required keys (`student_id`, `name`, `age`, `department`, `semester`, `email`, `attendance`, `marks`).
2. Normalize `student_id` to uppercase (`STU1016`), `email` to lowercase, and strip extra whitespace from `name` and `department`.
3. Verify `age` ∈ `[16, 80]`, `semester` ∈ `[1, 8]`, `attendance` ∈ `[0, 100]`, and every mark ∈ `[0, 100]`.
4. Check if any existing record has the same `student_id` (`any(...)`); if found, raise `ValueError`.
5. Append validated record to `students` and atomically save to disk.

---

## Algorithm 3: Academic Metrics, Grade & Status Evaluation
**Input:** `marks` dictionary `{subject: score}`, `attendance` float  
**Output:** `{total_marks, average, grade, gpa, status, highest_subject, lowest_subject}`

1. Extract scores list from `marks`.
2. Compute `total_marks = round(sum(scores), 2)` and `average = round(total_marks / len(scores), 2)`.
3. Determine `grade` and `gpa` using descending threshold comparisons (`>=90 -> A+/4.0`, ..., `<40 -> F/0.0`).
4. Check `all_passed = all(score >= 40.0 for score in scores)` and `att_ok = (attendance >= 75.0)`.
5. Assign status:
   - Both true -> `"Pass"`
   - Both false -> `"Fail & Detained"`
   - Only `att_ok` false -> `"Detained (Low Attendance)"`
   - Only `all_passed` false -> `"Fail"`
6. Pair subjects and scores via `zip()` and find extremes using `max()` and `min()`.

---

## Algorithm 4: Class Performance & At-Risk Analytics
**Input:** List of `students`  
**Output:** Aggregated `stats` dictionary

1. Enrich every record via `map(enrich_student_metrics, students)`.
2. Sort enriched records descending by `average` to determine rank, topper (`index 0`), and lowest performer (`index -1`).
3. Compute `class_average` and `median_average` from sorted scores.
4. Use `filter()` to isolate passing students and at-risk students (`status != "Pass"` or `average < 60` or `attendance < 75`).
5. Loop through each subject to compute mean, max, min, spread (`abs(max - min)`), pass count, and subject topper.
6. Group records by unique sorted department names to calculate department averages and attendance.
