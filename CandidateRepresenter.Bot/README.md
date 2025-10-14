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
- [ ] Set up the basic Question and Answer database useing the same postgres stack we're use to
    - Data model
        - Interview Context
            - Complete Job Description data model from JobTracker
            - Company Complete Company Description from JobTracker
            - Interview Type (simulated or real)
        - QuestionsAndAnswers
            - Context ID
            - Question
            - Answer
- [ ] Create a Get QuestionExamples tool \(which for the moment will get all q and a of a single user\)
- [ ] Create the basic LangGraph agent which includes system prompt \(which will include a yaml representation of the CV\) and the tool use to QuestionExamples
- [ ] Build out a simple test case in which we'll challenge it on questions which are
    - Exactly the same as those in the example set (simple recall)
    - Slightly different question (reformulation) but should get the same answer