# Site learning and pathways contract

This directory contains public, synthetic fixtures for the future whole-site learning
and pathways assistant described in the portfolio preview.

The assistant is not live yet. These fixtures freeze the response shape before a
provider adapter, web access, conversation storage, or public chat surface is built.
The response contract keeps the access-and-disability route alongside learning,
research, portfolio, navigation, and work-pathway routes so a question can be routed
across the site without creating a separate chatbot.

The fixtures use synthetic identifiers and placeholder wording. They do not represent a
real person, medical conclusion, benefits decision, employment promise, or resource
availability. Resource entries use identifiers only because the future resource catalog
must be reviewed separately from the response contract.

`scenario-manifest.json` is a separate declarative manifest rather than a built-in
tool/evidence scenario pack. It records expected routes, boundary codes, lane
requirements, and professional follow-up domains without storing prompts, responses,
URLs, commands, or executable predicates. Keeping it separate avoids changing the
harness's existing built-in pack fingerprints and replay baseline.

The integration test validates the positive and refusal examples against
`schemas/site-learning-pathways-response-v1.json` and proves that a response missing
required uncertainty evidence is rejected.
