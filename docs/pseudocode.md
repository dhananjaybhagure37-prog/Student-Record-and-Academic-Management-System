# Pseudocode — Assignment 6615

## 1. Main Program Loop
```text
BEGIN Main
    LOAD students <- load_students("data/students.json")
    IF load fails THEN
        PRINT fatal error message
        TERMINATE
    END IF

    LOOP FOREVER
        DISPLAY Menu Options 1..9
        READ choice

        TRY
            CASE choice OF
                1: CALL handle_add_student(students, DATA_FILE)
                2: CALL handle_view_students(students)
                3: CALL handle_search_students(students)
                4: CALL handle_update_student(students, DATA_FILE)
                5: CALL handle_delete_student(students, DATA_FILE)
                6: READ sid; PRINT generate_student_transcript(get_student_by_id(students, sid))
                7: CALL handle_reports_menu(students)
                8: CALL export_all_reports(students, REPORTS_DIR)
                9: PRINT "Goodbye"; BREAK
                OTHERWISE: PRINT "Invalid option"
            END CASE
        CATCH ValueError, KeyError, TypeError, RuntimeError AS err
            PRINT "[Operation Error]", err
        END TRY
    END LOOP
END Main
```

## 2. Atomic JSON Save
```text
FUNCTION save_students(file_path, students, metadata)
    IF file_path exists THEN
        COPY file_path TO file_path.bak
    END IF

    payload <- { "metadata": updated_metadata, "students": students }
    temp_path <- file_path + ".tmp"

    TRY
        OPEN temp_path FOR WRITE
        SERIALIZE payload AS JSON INTO temp_path
        CLOSE temp_path
        ATOMICALLY REPLACE file_path WITH temp_path
    CATCH OSError AS err
        DELETE temp_path IF EXISTS
        RAISE RuntimeError(err)
    END TRY
END FUNCTION
```

## 3. Update & Delete CRUD Operations
```text
FUNCTION update_student(students, student_id, updates)
    index <- find_student_index(students, student_id)
    record <- COPY OF students[index]

    FOR EACH field, value IN updates DO
        VALIDATE field value using appropriate validator
        SET record[field] <- validated_value
    END FOR

    students[index] <- record
    RETURN record
END FUNCTION

FUNCTION delete_student(students, student_id)
    index <- find_student_index(students, student_id)
    removed <- REMOVE element AT index FROM students
    RETURN removed
END FUNCTION
```
