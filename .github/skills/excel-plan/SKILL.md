---
name: excel-plan
description: Create a structured Excel workbook for project plans, milestones, task dependencies, risks, and decisions.
---

# Excel project plan

Create an `.xlsx` workbook only when the user asks for an Excel plan or selects
this skill as a deliverable.

## Workflow

1. Confirm the project scope and requested level of detail. Use known facts from
   the repository; leave unknown owners and dates blank rather than inventing
   them.
2. Build a workbook with an `Overview` sheet and a `Plan` sheet. Add `Risks` or
   `Decisions` only when the source information supports them.
3. Use task rows with stable IDs, task, description, dependency IDs, owner,
   planned start/end, status, acceptance criteria, and notes. Keep dependencies
   explicit and avoid implying that row order alone is a dependency.
4. Make it usable in Excel: freeze the header row, enable filters, set readable
   column widths, format dates consistently, distinguish headers, and use
   controlled status values where supported.
5. Do not silently install Python packages or other tools. Use an available
   XLSX-capable library/tool; if none is available, explain the blocker and ask
   before adding a dependency. Do not present CSV as an `.xlsx` substitute.
6. Re-open or inspect the finished workbook to verify sheet names, headers,
   formulas (if any), and that no required values were fabricated.

## Output

- Use the requested destination; otherwise place the workbook under `plans/`
  with a descriptive filename.
- Do not overwrite an existing workbook unless the user explicitly requests it.
- Return the file path and summarize the sheets and any fields left undecided.
