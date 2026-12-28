# Branches and releases

The branches of this repository and how a change reaches a release.

Sources: `core/rules/git-workflow.md`, `CONTRIBUTING.md`, `.github/workflows/validate.yml`, `.github/workflows/full.yml`

```mermaid
flowchart LR
    task["Task branch"]
    develop[("develop: integration, default")]
    release["release/x.y.z"]
    fix["Task branch: fix, changelog, version"]
    main[("main: production")]
    tag(["Tag vx.y.z"])
    hotfix["hotfix/x.y.z"]
    back["Merge-back branch"]
    backrel["Merge-back branch, release open"]

    develop -->|cut| task
    task -->|"pull request: checks"| develop
    develop -->|"cut, every two weeks"| release
    release -->|cut| fix
    fix -->|"pull request: checks"| release
    release -->|"release pull request: checks and full suite"| main
    main --> tag
    main -->|cut| hotfix
    hotfix -->|"pull request: checks and full suite"| main
    develop -->|cut| back
    main -.->|"merged into"| back
    back -->|"pull request: merge commit"| develop
    release -->|cut| backrel
    main -.->|"merged into"| backrel
    backrel -->|"pull request: merge commit"| release
```
