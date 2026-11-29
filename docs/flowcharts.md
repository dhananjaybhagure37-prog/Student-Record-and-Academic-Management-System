# Flowcharts — Assignment 6615

## 1. Main Application Control Flow

![Main Menu Flowchart](images/flowchart_main_menu.png)

```mermaid
flowchart TD
    A([Start Program]) --> B[Load students.json]
    B --> C{JSON Valid?}
    C -- No --> D[Backup Corrupted File & Show Error]
    D --> Z([Exit])
    C -- Yes --> E[Display Main Menu 1-9]
    E --> F{Read User Choice}
    F -- 1: Create --> G[Validate Input & Save JSON]
    F -- 2: Read --> H[Sort & Display Table]
    F -- 3: Search --> I[Filter by ID/Name/Dept]
    F -- 4: Update --> J[Lookup ID & Update Fields/Marks]
    F -- 5: Delete --> K[Confirm & Remove Record]
    F -- 6-8: Reports --> L[Calculate Metrics & Generate/Export Reports]
    F -- 9: Exit --> Z
    G & H & I & J & K & L --> E
```

---

## 2. CRUD & JSON Persistence Flow

![CRUD Operations Flowchart](images/flowchart_crud_operations.png)

```mermaid
flowchart LR
    A([CRUD Request]) --> B[Validate Student ID & Fields]
    B --> C{Validation Passed?}
    C -- No --> D[Raise ValueError / TypeError]
    C -- Yes --> E{Operation Type}
    E -- Create --> F{Duplicate ID?}
    F -- Yes --> D
    F -- No --> G[Append Student]
    E -- Update / Delete --> H{ID Exists?}
    H -- No --> I[Raise KeyError]
    H -- Yes --> J[Modify / Pop Record]
    G & J --> K[Write .json.bak & .json.tmp]
    K --> L[Atomic os.replace to students.json]
```

---

## 3. Grade, GPA & Report Pipeline

![Grade and Report Flowchart](images/flowchart_grade_report.png)

```mermaid
flowchart TD
    A([Student Record]) --> B["sum(marks) / len(marks)"]
    B --> C[Map Average to Grade & GPA]
    A --> D{"all(mark >= 40) AND attendance >= 75%?"}
    D -- Both True --> E[Status: Pass]
    D -- Low Att Only --> F[Status: Detained]
    D -- Low Marks Only --> G[Status: Fail]
    D -- Both False --> H[Status: Fail & Detained]
    C & E & F & G & H --> I[Format Transcript & Class Summary Report]
    I --> J[Export TXT & JSON Reports]
```
