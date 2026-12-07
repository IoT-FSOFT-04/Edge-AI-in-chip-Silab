---
name: html-report
description: Create a clear, evidence-based, self-contained HTML report from project analysis, test results, comparisons, or implementation status.
---

# HTML report

Create a standalone HTML file only when the user asks for an HTML report or
selects this skill as a deliverable.

## Workflow

1. Confirm the report's audience, question, evidence, and output location. If
   these are already clear, proceed without asking.
2. Read the relevant source material and distinguish verified facts, estimates,
   and unresolved questions. Do not invent dates, metrics, or conclusions.
3. Organize the report around a short summary, findings, supporting evidence,
   risks or limitations, and next steps as appropriate to the request.
4. Write one self-contained `.html` file with embedded CSS. Use semantic HTML,
   accessible contrast, responsive layout, and tables or inline SVG where they
   make the evidence easier to understand.
5. Keep all content local: do not load scripts, fonts, stylesheets, images, or
   data from a CDN or other external service. Escape untrusted text before
   inserting it into HTML.
6. Link workspace files with relative paths when the report will live in the
   repository. Do not include secrets or unrelated source code.
7. Re-open the generated file and verify its structure, links, and key claims.
   Do not claim browser validation unless a browser check was performed.

## Output

- Use the requested destination; otherwise place the report under `reports/`
  and choose a descriptive filename.
- Do not overwrite an existing report unless the user explicitly requests it.
- Return the file path and a brief summary of what the report covers.
