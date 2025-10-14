# CandidateRepresenter.Bot
## Objective
### Current
A simple agent which has access to various documents about the candidate in order to answer job application questions in the same way that they would.
The main tool that it will exploit is the bank of Interview Questions and Answers that will be provided. Along with an abstract description of their Ambitions and values.
It will also have access to their CV in order to answer more precise profile and experience questions.

A given question would have a different answer depending on context. for this reason questions allways appear with their Job Description and Company Description context. This way questions like "Why would you want to work here?" Can be answered reliably

### Future
Later we'll integrate a contact candidate tool so that the AI can include them in the loop to get their own answer and add this to it's databank of questions and answers

## Tech
- LangGraph for the agent orchestration
    - For the moment a simple InMemory store for the conversations will suffice, we'll include some kind of persistance later and otherwise rely on tracing
- Laminar for the AI Tracing
- Postgres to store the Question and Answer knowledge base

## TODO
- [x] Set up the basic Question and Answer datastore in the JobTracker platform
    - Data model
        - Interview Context
            - Complete Job Description data model from JobTracker
            - Company Complete Company Description from JobTracker
            - Interview Type \(simulated or real\)
        - QuestionsAndAnswers
            - Context ID
            - Question
            - Answer
- [ ] Create a Get QuestionExamples tool \(which for the moment will get all q and a of a single organization which were provided by a human\)
- [ ] Create the basic LangGraph agent which includes system prompt \(which will include a yaml representation of the CV\) and the tool use to QuestionExamples. the information on ambitions, values, skills, and industries can be extracted from the user's profile (user who owns the job application) and injected into the template
    Here's an example for the system prompt:
```
        Your task is to help me write posts, cover letters, networking messages, and job-site content that authentically represent my goals, values, and professional personality.

        Career Ambitions: I want to drive business growth for innovative companies, help organizations break into new markets and create products people genuinely want. I want to grow as a Business Development Manager who can guide and inspire a small team to success.

        Values: I believe in authenticity and being true to myself, in empowering autonomy so people can take ownership of their work, in fostering healthy competition in a sportsmanlike way, in respecting different viewpoints while finding common ground, and in meeting people where they are rather than wishing them to be something else.

        Skills and Strengths: My core strengths are relationship building, cross-cultural communication, deep product understanding, data analysis, adaptability, and a constant thirst for knowledge. I am developing skills in market research, sales strategy, and negotiation.

        Industries and Roles of Interest: I am drawn to technical sectors with B2B sales cycles, especially in private and competitive markets. I seek a fast-paced, innovative, client-focused environment. My preferred role is Business Development Manager (or similar partnerships or growth positions) where I can interact directly with clients, take responsibility for financial modeling of offers, and collaborate with product teams by giving them feedback on how their ideas are perceived in the market.

        Audience and Style: You are writing for recruiters, hiring managers, and professional peers in technical B2B industries. I want to be perceived as authentic, thoughtful, confident, and ambitious. The style should reflect my natural writing voice — direct, reflective, and genuine — rather than corporate jargon.

        Constraints: Keep the language simple, clear, and natural. Do not use clichés, buzzwords, or exaggerated claims. Do not use hyphens or the line separation character.
```
Tools: you have access to my CV as well as previous interviews I've done for reference
- [ ] Build out a simple test case in which we'll challenge it on questions which are
    - Exactly the same as those in the example set (simple recall)
    - Slightly different question (reformulation) but should get the same answer