# openforge-task-hook
# OpenForge Task Hook

A local web tool for [OpenForge](https://openforge.gov.in). It creates tasks in bulk with auto-linked timesheet entries, keeps task and timesheet statuses in sync, and manages end dates.

Built with plain HTML/JS and a small Python proxy. The proxy is needed because the browser can't call openforge.gov.in directly (CORS).

## Features

- **Create tasks:** create one or more tasks in the *Service tracker*. Assigned to, priority, status, category, complexity and start dates are filled in automatically. The **Actual End Date** defaults to today and can be changed.
- **Auto timesheet:** for each task, a linked timesheet entry is created in the *Technical Project* tracker and the link is checked.
- **Update task by ID:** edit summary, description, status, category, assigned by/to and Actual End Date. Changing a task's status also updates the linked timesheet's status.
- **My pending tasks:** this month's open tasks assigned to you. Click a row to edit it.
- **Check link:** shows a task's cross-references, plus a daily list of tasks with their timesheet links and statuses. It can filter by status, create missing timesheets and sync statuses that don't match.
- **Fast:** all data loads once when the page opens. API responses are kept in memory for 2 minutes, and the Refresh buttons fetch fresh data.

## Requirements

- Python 3.8+ (no extra packages)
- A modern browser
- An OpenForge account with access to the project's *Service tracker* and *Technical Project* trackers

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/<your-username>/<repo-name>.git
   cd <repo-name>
   ```
2. Keep `openforge.html` and `openforge_server.py` in the same folder.
3. (Optional) Auto-login: set your credentials locally at the top of `openforge_server.py`:
   ```python
   USERNAME = "your-username"
   PASSWORD = "your-password"
   ```
   If you leave them empty, the app shows a login form instead.

> ⚠️ Never commit real credentials. Keep `USERNAME`/`PASSWORD` empty in the repo, and clear `DEFAULT_USER`/`DEFAULT_PASS` in `openforge.html` too.

## Run

```bash
python openforge_server.py
```

This opens **http://localhost:8765** in your browser. Keep the terminal open while you use the app, and press `Ctrl+C` to stop it.

## Usage

1. **Login:** happens automatically if credentials are set; otherwise use the login form.
2. **Create tasks:** fill in the Summary, an optional description, the Actual End Date and Assigned By, then click **Submit to OpenForge**. Use **+ Add another task** for several tasks at once.
3. **Update task by ID:** click a pending task or enter an ID, then click **Load**, edit the fields and click **Save changes**.
4. **Check link:** enter a task ID and click **Check**, or browse the daily list by date and status.

## Configuration

These constants are at the top of the `<script>` in `openforge.html`:

| Constant | Purpose |
|---|---|
| `ASSIGNERS` | People shown as "Assigned By" choices |
| `TRACKER_NAME` | Task tracker name (default: `service tracker`) |
| `TIMESHEET_TRACKER` | Timesheet tracker name (default: `technical project`) |
| `FIXED` | Default priority, status, category and complexity for new tasks |
| `TIMESHEET` | Default values for timesheet fields |

## Notes

- Changes are saved directly on OpenForge.
- Edits made on the OpenForge website can take up to 2 minutes to show here; click **Refresh** to see them sooner.
- Field matching is by label. For example, the end date field must start with "Actual End Date" or "Actual Completion Date".
