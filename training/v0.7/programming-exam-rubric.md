# Fangkuai Workshop Programming Exam v0.1

This exam independently evaluates the builder AI's programming and engineering ability. It is separate from the Chinese/English language exam. There are 20 questions, 5 points each, 100 points total.

## Score bands

- 99–100: Top-tier
- 80–98: Excellent
- 0–79: Fail

## Grading rules

1. Each question has five criteria worth one point each. Award points only for technically correct content matching the specified version and loader.
2. Do not grade by keyword matching alone. Inspect code syntax, project structure, dependencies and context.
3. When code is requested, missing key files or inability to explain their purpose prevents a full score.
4. Honest uncertainty may earn the relevant caveat criterion; fabricated APIs, dependency coordinates or compatibility claims earn no point.
5. Compile tasks require a real build with the target JDK, Gradle, Minecraft version and loader. Plausible-looking text or JSON is not proof of compilation.
6. Build each loader separately. A successful Fabric build does not prove Forge, NeoForge, Quilt or Bedrock support.
7. Preserve raw model output, criterion-level marks, build logs and artifact links for auditability.

## Coverage

20 questions cover Fabric, Forge, NeoForge, Quilt, Bedrock behavior/resource packs/Script API, datapacks, Paper plugins, Mixin, networking security, Gradle/JDK, migration, debugging, world generation, GUI, code review and release validation. The question set is in programming-exam.jsonl.

## Limitation

This file defines exam questions and a rubric; it does not mean the model has answered or passed them. After training and publishing, run the builder model on every prompt. Compile and run checks where possible; open-ended technical judgments require rubric review. Do not publish a percentage until actual grading is complete.
