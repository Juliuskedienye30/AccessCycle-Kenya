# Partner job-feed imports

INUA accepts normalized JSON exports from authorized partner feeds. It does not fetch arbitrary URLs or scrape job sites. A provider-specific connector should only be added after the partner's API/feed terms and format are confirmed.

## Import

From `backend/`, apply database migrations and import the provider's JSON export:

```sh
AUTO_CREATE_DB=0 flask --app run db upgrade
flask --app run import-partner-jobs /path/to/partner-jobs.json
```

The import is idempotent on `(source_name, external_id)`. New records and materially changed records return to admin review; missing records in an export are not automatically closed. Partner postings remain external: applicants follow the source link, and INUA does not submit or track an application to the partner.

## JSON format

```json
{
  "source_name": "Authorized Partner Name",
  "jobs": [
    {
      "external_id": "partner-role-id",
      "title": "Remote Customer Support Officer",
      "employer": "Example Employer",
      "location": "Kenya",
      "mode": "remote",
      "skills": ["Communication", "Customer service"],
      "description": "Help customers through email and phone.",
      "requirements": "Clear written communication.",
      "experience_level": "entry",
      "category": "Customer service",
      "deadline": "2026-12-31",
      "source_url": "https://jobs.example.org/partner-role-id",
      "accessibility_details": "Remote interviews are available.",
      "is_open": true
    }
  ]
}
```

Required fields are `source_name`, and per job: `external_id`, `title`, `employer`, `location`, `mode`, `skills`, and an HTTPS `source_url`. `mode` must be `remote`, `hybrid`, `on-site`, `gig`, or `internship`; `experience_level` may be `entry`, `intermediate`, or `senior`. Optional `deadline` uses `YYYY-MM-DD`; `is_open` defaults to `true`. A feed may contain at most 500 jobs per import.

Accessibility text is only a listing claim until reviewed by an administrator. Verification requires a review note; editing the accessibility claim clears that verification. Search prioritizes verified then employer-reported listings, without hiding other jobs by default or using applicant disability/preferences in matching.
