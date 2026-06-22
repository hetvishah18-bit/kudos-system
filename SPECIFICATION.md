# Kudos System Specification

## Functional Requirements

### User Stories

1. As an authenticated employee, I can select another employee from a list so I can give kudos to the correct colleague.
2. As an authenticated employee, I can write a short message of appreciation so I can explain why the colleague deserves recognition.
3. As an authenticated employee, I can submit kudos so it is stored in the system.
4. As an authenticated employee, I can view a public feed of recent kudos on the dashboard.
5. As an administrator, I can hide or delete inappropriate kudos messages.
6. As the system, I can validate submissions so empty, duplicate, oversized, or invalid messages are rejected.

## Acceptance Criteria

- Users can select a recipient from a list of colleagues.
- Users cannot give kudos to themselves.
- Kudos messages are required.
- Kudos messages must be 500 characters or fewer.
- Recently submitted visible kudos appear in reverse chronological order.
- Hidden kudos do not appear in the public dashboard feed.
- Administrators can view all kudos, including hidden kudos.
- Administrators can hide kudos and provide a moderation reason.
- Administrators can delete inappropriate kudos.
- Normal users cannot moderate kudos.
- Invalid input displays a clear error message.

## Technical Design

### Database Schema

#### users

| Field | Type | Notes |
|---|---|---|
| id | INTEGER PRIMARY KEY | Unique user ID |
| name | TEXT NOT NULL | Employee display name |
| email | TEXT UNIQUE NOT NULL | Employee email |
| is_admin | BOOLEAN DEFAULT false | Whether the user has admin permissions |

#### kudos

| Field | Type | Notes |
|---|---|---|
| id | INTEGER PRIMARY KEY | Unique kudos ID |
| sender_id | INTEGER NOT NULL | References users.id |
| recipient_id | INTEGER NOT NULL | References users.id |
| message | TEXT NOT NULL | Appreciation message |
| created_at | TEXT NOT NULL | Submission timestamp |
| is_visible | BOOLEAN DEFAULT true | Controls public feed visibility |
| moderated_by | INTEGER NULL | Admin user who moderated the message |
| moderated_at | TEXT NULL | Moderation timestamp |
| reason_for_moderation | TEXT NULL | Reason for hiding the message |

### API / Route Design

#### GET /
Displays the public dashboard feed and kudos submission form.

#### POST /kudos
Creates a new kudos message.

Validation:
- Sender exists
- Recipient exists
- Sender is not recipient
- Message is not empty
- Message is 500 characters or fewer

#### GET /admin
Displays the moderation dashboard for administrators.

#### POST /admin/kudos/<id>/hide
Hides a kudos message and stores moderation metadata.

#### POST /admin/kudos/<id>/delete
Deletes a kudos message.

## Frontend Components

- Dashboard page
- Kudos submission form
- Recent kudos feed
- Kudos card
- Admin moderation page

## Security Considerations

- Server-side validation is required.
- Only administrators can hide or delete kudos.
- User input is escaped by the template engine.
- Self-kudos is blocked.
- Hidden messages are excluded from the public feed.

## Performance Considerations

- Recent feed is limited to the most recent 20 visible kudos.
- The database includes indexes on `created_at`, `is_visible`, and `recipient_id`.
- Future production versions should add pagination and caching.

## Error Handling and Logging

- Invalid submissions return user-friendly error messages.
- Unauthorized moderation attempts are rejected.
- Server errors should be logged in production.

## Implementation Plan

1. Create Flask project structure.
2. Create SQLite schema for users and kudos.
3. Seed sample users.
4. Build dashboard route.
5. Build kudos submission route.
6. Add validation rules.
7. Build public feed query using `is_visible = true`.
8. Build admin moderation page.
9. Add hide functionality.
10. Add delete functionality.
11. Add unit tests.
12. Add README and Git instructions.

## Testing Strategy

Tests cover:
- Valid kudos creation
- Rejecting self-kudos
- Rejecting empty messages
- Rejecting messages over 500 characters
- Hiding kudos as an admin
- Blocking non-admin moderation
- Deleting kudos as an admin

## Deployment Considerations

For production, replace demo user selection with company authentication, use a production database such as PostgreSQL, add audit logging, rate limiting, pagination, and CI/CD tests.
