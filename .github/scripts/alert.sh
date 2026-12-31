#!/usr/bin/env bash
# One open issue per kind of problem, so a long outage doesn't flood the inbox.
#   alert.sh open  <label> <title> <details>   open an issue, or add to the one already open
#   alert.sh clear <label> <details>           close it once the problem is fixed
# ALERT_REPEAT=no: when the issue is already open, leave it alone instead of commenting.
set -euo pipefail
action=$1 label=$2
number=$(gh issue list --state open --label "$label" --limit 1 --json number --jq '.[0].number // empty')

case $action in
  open)
    title=$3 details=$4
    if [ -z "$number" ]; then       # assigned to the owner: GitHub emails an assignment, not a new issue by itself (tested December 30, 2026)
      gh label create "$label" --color B60205 --description "Opened and closed automatically" --force
      gh issue create --title "$title" --label "$label" --label bug --assignee "${GITHUB_REPOSITORY_OWNER}" --body "$details"
    elif [ "${ALERT_REPEAT:-yes}" = yes ]; then
      gh issue comment "$number" --body "Still failing. $details"
    fi ;;
  clear)
    details=$3
    if [ -n "$number" ]; then gh issue close "$number" --comment "Fixed. $details"; fi ;;
  *) echo "unknown action: $action" >&2; exit 2 ;;
esac
