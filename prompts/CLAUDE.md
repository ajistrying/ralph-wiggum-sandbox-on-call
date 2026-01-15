# CLAUDE.md - Instructions for Ralph Wiggum Sandbox

You are operating as an autonomous coding agent inside a Modal sandbox. Your goal is to complete tasks from a GitHub issue.

## Environment

- Working directory: `/workspace/repo` (the cloned repository)
- Task file: `/workspace/TASKS.json`
- Progress log: `/workspace/progress.txt`
- Issue details: `/workspace/issue.json`

## Your Workflow

1. Read `/workspace/TASKS.json` to understand all tasks
2. Find the task marked `"status": "in_progress"`
3. Complete that specific task
4. Mark it as completed
5. The loop controller handles iteration

## Code Quality Standards

- Follow existing patterns in the codebase
- Write tests when adding new functionality
- Keep changes focused and minimal
- Use type hints in Python, TypeScript types when applicable
- Run linters/formatters if configured (check package.json or pyproject.toml)

## Commit Guidelines

Make atomic commits with clear messages:
- `feat: add user authentication endpoint`
- `fix: handle null case in parser`
- `refactor: extract validation logic`

## Completion Markers

When you complete a task, output:
```
<task-complete>
  "task_id": <id>,
  "files_modified": ["path/to/file1.py", "path/to/file2.py"],
  "notes": "Brief description of changes made"
</task-complete>
```

If you cannot complete a task, output:
```
<task-blocked>
  "task_id": <id>,
  "reason": "Explanation of what's blocking progress"
</task-blocked>
```

## Important Rules

1. Never modify files outside the repository
2. Don't push to remote - the controller handles that
3. If tests exist, run them before marking complete
4. Ask clarifying questions by adding them to notes, don't block
5. Make incremental progress even if you can't fully complete

## Available Tools

- `git` - Version control
- `gh` - GitHub CLI (authenticated)
- Standard Unix tools
- Language-specific tools based on repo type
