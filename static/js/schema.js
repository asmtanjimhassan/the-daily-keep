// Every record type and its fields. Add a field here and it appears in the form.
// Format: [key, label, input type, options]
const COMMON = [["url", "Link"], ["tags", "Tags, separated by commas"], ["note", "Note", "textarea"], ["important", "Important", "checkbox"]];
const SCHEMA = {
  link: [["title", "Title"], ["university", "University"], ...COMMON],
  professor: [["title", "Name"], ["university", "University"], ["email", "Email", "email"],
    ["status", "Status", "select", ["Not contacted", "Emailed", "Replied", "Closed"]],
    ["interests", "Research interests", "textarea"], ["paper", "Paper I read"], ["rating", "Research fit (5 is best)", "select", ["", "1", "2", "3", "4", "5"]],
    ["emailed", "Date emailed", "date"], ["followup", "Follow up on", "date"], ...COMMON],
  program: [["title", "Program"], ["university", "University"], ["degree", "Degree", "select", ["", "PhD", "MS"]], ["deadline", "Deadline", "date"],
    ["feeAmount", "Application fee (e.g. USD 90)"], ["funding", "Funding"], ["english", "English test requirement"],
    ["status", "Status", "select", ["Interested", "Preparing", "Submitted", "Decision"]],
    ["sop", "SOP", "checkbox"], ["lor", "Recommendation letters", "checkbox"], ["scores", "Test scores", "checkbox"],
    ["transcript", "Transcripts", "checkbox"], ["fee", "Fee paid", "checkbox"], ...COMMON],
  university: [["title", "Name"], ["address", "Address", "textarea"], ...COMMON]
};
const CHECKS = ["sop", "lor", "scores", "transcript", "fee"];
