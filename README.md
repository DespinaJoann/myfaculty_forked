# myfaculty (Fork)

This repository is a fork of the original `myfaculty` [project](https://github.com/thomaskamalakis/myfaculty) by Thomas Kamalakis.

It is maintained strictly for exploring and understanding the codebase, examining the overall setup, skeleton, and architecture, and evaluating how and whether to integrate a custom application (`research_calls`) while reusing existing utilities and services (such as authentication, database/queue/worker infrastructure, profiles, scopes, curricula, HRMS, and mailer). `research_calls` will be a research project management module built on top of this foundation.

## Retained Apps

- `core`
- `myprofile`
- `scopes`
- `mailer`
- `curricula`
- `hrms`

---

## Notes

> ### **Disclaimer:**
>
> `main` currently keeps only the stabilized base skeleton. I'm in the early days of building out the new module over on the **`dev` branch**. So, head over to dev to follow the progress :)

### `research_calls` structure

A rough, hasty first sketch of the `research_calls` app structure, kept on the dev branch while I build and iterate on top of the project skeleton :P.

```zsh
research_calls/
├── __init__.py
├── apps.py
├── models.py          # Basic models +  READ-ONLY & no-delete rules
├── permissions.py     # Role checks/ controle (Applicant, HR_Admin, Evaluator) & scopes
├── admin.py           # Administrating with respect to the no-delete rule
├── services/          # Flow logic + external calls (e.g. projects, protocol ...)
├── forms.py
├── views.py
└── templates/         # TODO: to be me made ....
    └── research_calls/
```
