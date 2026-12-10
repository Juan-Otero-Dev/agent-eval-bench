# Interview notes: agent eval bench

These are the choices I made and why, so I can defend every one of them in a conversation.

## Why rules and not an AI judge

Every order here has one right answer, so a plain comparison is exact, free and gives the same grade every time. An AI
judge earns its place when answers are open-ended, like a written reply to a customer. Using one here would be like
hiring an inspector to check whether a light switch is on. If they ask "what about answers that aren't exact?", the
answer is that I would add a judge for that field only and keep the rules for everything a rule can decide.

## Why frozen-by-ground counts twice

A wrong review flag costs a person a minute. Frozen food on a ground truck costs a customer their order and the store
their trust. The report counts safety failures on their own line, so a version that passes more cases while breaking
one safety rule never looks like a win.

## Why recorded runs

A recruiter or a teammate can see the whole thing work with no key and no cost, and the results never drift between
two people looking at them. The sample runs are labeled as hand-written, because a demo that pretends to be model
output is a lie waiting to be found.

## Why one dependency, and only for live runs

The grader, the report and the tests use only Python's standard library, so anyone can check my work on a clean
machine. The official Anthropic SDK is imported only inside the live run, so it is needed only when you actually call
Claude.

## The model settings

- `claude-opus-5-5`, the current default model.
- Low effort, because sorting an order is a simple call and the bench runs it 30 times.
- A generous token ceiling, because this model always thinks first and that thinking counts against the ceiling. An
  answer that still gets cut off stops the run instead of being graded as a wrong answer.
- Each answer is saved the moment it arrives, so a failure on order 29 keeps the 28 answers already paid for.
- A JSON schema on the output, so every answer has exactly the three fields the grader expects and nothing else.
- Server-side fallbacks, so a declined request is retried on another model inside the same call, and a refusal
  that still gets through stops the run with the order id instead of saving a bad answer.

## Why the report changes only show flips

Thirty rows of "passed" hide the story. The report shows the summary first and then only the orders whose result
changed between the two versions, which is the question anyone reviewing a prompt change actually asks.

## Semantic HTML

The report uses `main`, `section` with a labeled heading, tables whose headers carry `scope` and a `lang`
attribute, so a screen reader can move through it by heading and by table.

## What I left out on purpose

A web server, charts, model comparisons and cost tracking. Each is a good next step and none is needed to answer the
one question this bench exists for.
