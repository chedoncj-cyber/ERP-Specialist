# Workflow: Generate All ERP Implementation Documents

## Objective
Orchestrate the generation of a complete set of ERP implementation documentation based on business process inputs and selected document types.

## Supported Document Types

### Word Documents (.docx)
| Type | Description |
|------|-------------|
| FRD | Functional Requirements Document |
| FDD | Functional Design Document |
| Technical Spec | Technical Specification Document |
| Training Manual (User) | End User Training Manual |
| Training Manual (Admin) | Administrator Training Manual |
| Config Guide | System Configuration Guide |
| Project Charter | Project authorization and governance |
| Gap Analysis | Fit/gap analysis report |
| Change Management Plan | OCM strategy and communication plan |
| Go-Live Checklist | Readiness and cutover checklist |

### Excel Workbooks (.xlsx)
| Type | Description |
|------|-------------|
| Project Plan | Phases, tasks, milestones, RACI matrix |
| Data Migration Templates | Templates for all migration objects |
| Gap Analysis Workbook | Interactive gap tracker with dashboard |
| UAT Test Scripts | Test scenarios, defect log, sign-off sheet |
| Configuration Workbook | Config tracker with status tracking |

## Process Flow

```
User Input → Document Builder → AI Generator → Document Formatter → Output Files
     ↓              ↓                ↓                  ↓              ↓
  Business      Reads ERP        Calls Claude       python-docx      .tmp/
  Process +     Knowledge        API with ERP-    / openpyxl       *.docx
  ERP +         Base for         specific          creates          *.xlsx
  Modules       context          prompt            formatted
                                                   documents
```

## Generation Sequence (for best results)
1. **Project Charter** — Defines project scope (no AI dependency)
2. **Gap Analysis** — Identifies requirements vs. standard fit
3. **FRD** — Captures all requirements (uses gap analysis insights)
4. **FDD** — Designs solution (uses FRD as reference)
5. **Technical Spec** — Technical details (uses FDD as reference)
6. **Configuration Guide** — Setup instructions
7. **Data Migration Templates** — Migration workbooks (no AI needed)
8. **Training Manual (User)** — End user guide
9. **Training Manual (Admin)** — Admin guide
10. **UAT Scripts** — Testing scenarios
11. **Change Management Plan** — OCM strategy
12. **Project Plan** — Timeline and tasks (no AI needed)
13. **Go-Live Checklist** — Readiness checklist

## Quality Standards
All generated documents must:
- Include professional cover page with company name and ERP system
- Have consistent header/footer with document title and confidentiality marking
- Include revision history table
- Use ERP-specific terminology (transactions, module names, configuration areas)
- Be complete enough to be reviewed by both business and technical teams
- Be editable for client customization

## Error Handling
- If AI generation fails for a document: skip it, log the error, continue with remaining documents
- If Word/Excel generation fails: save raw JSON to .tmp/ as fallback
- Report all errors in job status response

## Performance Considerations
- Documents are generated sequentially to avoid API rate limits
- Each document typically takes 30-90 seconds (AI generation + formatting)
- Full document set (~15 docs) takes approximately 15-30 minutes
- Large modules lists may require longer AI generation time

## Rate Limit Handling
- Claude API has rate limits (tokens per minute)
- If rate limited: wait 60 seconds and retry
- FDD generation may hit token limits with large FRDs — truncate FRD summary if needed
