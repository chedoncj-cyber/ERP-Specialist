# Workflow: Generate Functional Requirements Document (FRD)

## Objective
Generate a complete, professional Functional Requirements Document (FRD) for an ERP implementation project based on business process inputs.

## Required Inputs
- `business_process`: Description of the business processes and challenges (free text)
- `erp_system`: Target ERP system (from supported list)
- `modules`: List of in-scope ERP modules
- `company_name`: Name of the company/organization
- `company_size`: Size of the company
- `industry`: Industry vertical

## Tools to Use
1. `tools/ai_generator.py` → `generate_frd()` — AI generates FRD content as structured JSON
2. `tools/word_generator.py` → `create_frd_document()` — Formats content into professional Word doc

## Expected Output
- Word document (.docx) with professional formatting
- Sections: Executive Summary, Background, Stakeholders, Functional Requirements (by module), Reporting, Integration, Data Migration, Non-Functional Requirements, Constraints, Open Issues
- Minimum 15-20 functional requirements
- File saved to `.tmp/` directory

## ERP-Specific Considerations
- SAP S/4HANA: Reference SAP Activate methodology, use SAP transaction codes
- D365 F&O: Reference FastTrack methodology, use D365 form names
- Oracle Fusion: Reference OUM methodology, use FBDI and subject area names
- Workday: Reference WDM methodology, use Workday worktag terminology
- NetSuite: Reference SuiteSuccess, use NetSuite saved search and SuiteScript terms

## Quality Checks
- All requirements are numbered and have acceptance criteria
- Priorities assigned using MoSCoW method
- Each requirement categorized as Standard / Gap / Configuration
- All in-scope modules covered
- Integration requirements include source/target systems
- Data migration objects include volume estimates

## Edge Cases
- If business_process is vague: generate common requirements for the selected modules
- If modules list is empty: use all standard modules for the ERP system
- If AI response fails: retry once, then return partial content with error note

## Output File Naming
`FRD_{company_name}_{erp_system}_{timestamp}.docx`
