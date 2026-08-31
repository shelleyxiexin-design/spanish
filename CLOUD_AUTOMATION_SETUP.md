# Cloud automation setup

The GitHub Actions workflow in `.github/workflows/spanish-scheduled-tasks.yml` replaces the three desktop Spanish automations once it has passed a manual test.

Add these GitHub Actions repository secrets under **Settings → Secrets and variables → Actions**:

- `OPENAI_API_KEY` — an OpenAI Platform project API key.
- `GMAIL_APP_PASSWORD` — a Google App Password for that account (requires two-step verification).

The sender and recipient are both preset to `shelleyxiexin@gmail.com` in the workflow.

Optional repository variable:

- `OPENAI_MODEL` — defaults to `gpt-5.4`.

Schedules use UTC but correspond to Hong Kong time:

- Tuesday 20:00 HKT — grammar clinic.
- Thursday 22:00 HKT — listening practice.
- Saturday 10:00 HKT — weekend reading.

Before pausing the desktop automations, run each workflow manually and confirm that all three emails arrive successfully.
