# JobTracker 
## Context
This software's objective is to serve as a collaborative platform for job applications with an API first design. This means it should be easy for people to extend it and integrate in to much broader workflows.
I built this first of all so that I could collaborate with AI agents in my Job Application pipeline thus offering a playground for hybrid AI + Human work.

## Data Model
a Job has the following properties
- ID
- External IDs
- Company
    - Link on offer
    - Company ID (as matched by our algorithms)
- Title
- Description
- Application Procedure (Used to determine which agents used to apply)
- Location
- Workload
- Contract Type
- Languages
- Publication Date
- Salary Bracket

A Company has the following properties
- ID
- External IDs
- Title
- Description
- Location
- Number of Employees

A Contact has the following properties
- ID
- Company ID
- Name (first and last)
- email
- phone

A job application has the following properties
- ID
- CV URI (probably in a blob storage)
- Resume URI (probably in a blob storage)
- Questions and Answers (this are filled in as pairs depending on what was requested in the form)

a Communication has the following properties
- ID
- Type (email, phone, text, LinkedIn)
- From (Contact ID)
- To (User ID)
- Date
- Content

An Interview has the following properties
- ID
- Conversation
    - message (from, content) (looks like a text chat)

A User (can be human or AI)
- ID
- Name
- Type (Human, AI)
- Organization IDs

An Organization (Groups Users)
- ID
- Name

