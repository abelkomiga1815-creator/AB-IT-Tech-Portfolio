# CORPORATE WEBSITE INTEGRATION GUIDE

## A. API Details

| Detail | Value |
|---|---|
| **Public API base URL** | `http://127.0.0.1:8002/api/v1` |
| **Published projects endpoint** | `GET /api/v1/public/projects/` |
| **Alternative endpoint** | `GET /api/v1/projects/` (also returns published projects only) |
| **HTTP method** | `GET` |
| **Authentication requirements** | None. Endpoint uses `AllowAny` permission and no authentication classes. Corporate Website visitors do not need to log in. |
| **Content-Type** | `application/json` |
| **Pagination** | Standard DRF pagination. Default page size is 12 items. Controlled via `page_size` query parameter (max 100). Pagination metadata included in response: `count`, `next`, `previous`, `results`. |
| **Filtering** | Controlled via `PublicProjectFilter`. Available query parameters: |
| | - `category` (slug of category, e.g. `web`) |
| | - `technology` (slug of technology, e.g. `django`) |
| | - `featured` (boolean, e.g. `true`/`false`) |
| | - `status` (project_status choice, e.g. `completed`, `in_progress`) |
| **Ordering** | Controlled via `ordering` query parameter. Supported fields: `display_order`, `created_at`, `updated_at`, `published_at`, `completion_date`, `title`. Default ordering is `display_order`, `-created_at`. |
| **Search** | Controlled via `search` query parameter. Searches across: `title`, `short_description`, `description`, `client_name`, `technologies__name`, `category__name`. |
| **Maximum page size** | 100 |


## B. Actual JSON Response

The following is a realistic response from `GET /api/v1/public/projects/` (page 1, default page size 12), using the `ProjectCardSerializer`:

```json
{
  "count": 5,
  "next": "http://127.0.0.1:8002/api/v1/public/projects/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "title": "Web Application Revamp",
      "slug": "web-application-revamp",
      "short_description": "A web application revamp",
      "cover_image": "http://127.0.0.1:8002/media/projects/covers/2024/03/ab1234567890abcdef1234567890ab.jpg",
      "cover_alt": "Screenshot of the web application dashboard",
      "category": {
        "name": "Web",
        "slug": "web"
      },
      "technologies": ["Django", "PostgreSQL", "Tailwind CSS"],
      "project_status": "completed",
      "is_featured": true,
      "completion_date": "2024-03-15",
      "published_at": "2024-06-01T10:30:00Z"
    }
  ]
}
```

A single project detail response from `GET /api/v1/public/projects/{slug}/` using `ProjectDetailSerializer`:

```json
{
  "id": 1,
  "title": "Web Application Revamp",
  "slug": "web-application-revamp",
  "short_description": "A web application revamp",
  "description": "We revamped the internal web application for AB IT Tech to improve user experience and performance.",
  "objectives": "Modernize the UI, improve page load times by 40%, and add responsive design.",
  "problem_statement": "The existing web application had a dated interface and slow load times on mobile devices.",
  "solution": "Built a new frontend with Tailwind CSS, optimized database queries, and deployed to AWS with CDN caching.",
  "cover_image": "http://127.0.0.1:8002/media/projects/covers/2024/03/ab1234567890abcdef1234567890ab.jpg",
  "cover_alt": "Screenshot of the web application dashboard",
  "category": {
    "name": "Web",
    "slug": "web"
  },
  "technologies": ["Django", "PostgreSQL", "Tailwind CSS"],
  "project_status": "completed",
  "is_featured": true,
  "live_demo_url": "https://demo.ab-it-tech.com/web-revamp",
  "source_code_url": "https://github.com/ab-it-tech/web-revamp",
  "client_name": "AB IT Tech",
  "seo_title": "Web Application Revamp - AB IT Tech",
  "seo_description": "A modern web application for AB IT Tech featuring responsive design and fast load times.",
  "images": [
    {
      "id": 1,
      "image": "http://127.0.0.1:8002/media/projects/gallery/2024/03/abcdef1234567890abcdef12345678.jpg",
      "caption": "Main dashboard screenshot",
      "alt_text": "Dashboard screenshot",
      "order": 0
    }
  ],
  "related_projects": [
    {
      "id": 2,
      "title": "Mobile App Redesign",
      "slug": "mobile-app-redesign",
      "short_description": "Mobile app redesign project",
      "cover_image": "http://127.0.0.1:8002/media/projects/covers/2024/02/xyz789.png",
      "category": {
        "name": "Mobile",
        "slug": "mobile"
      },
      "technologies": ["React Native", "Firebase"],
      "project_status": "completed"
    }
  ],
  "completion_date": "2024-03-15",
  "published_at": "2024-06-01T10:30:00Z",
  "created_at": "2024-01-15T08:00:00Z",
  "updated_at": "2024-06-01T10:30:00Z"
}
```

## C. Field Mapping

| API Field | Meaning | Optional |
|---|---|---|
| `id` | Database primary key (integer) | No |
| `title` | Project title | No |
| `slug` | URL-friendly unique identifier | No |
| `short_description` | Brief project summary (max 300 chars) | No |
| `description` | Full project description | Yes |
| `objectives` | Project objectives/goals | Yes |
| `problem_statement` | Problem the project addressed | Yes |
| `solution` | Solution implemented | Yes |
| `cover_image` | Main cover image URL | Yes |
| `cover_alt` | Alt text for cover image | Yes |
| `category` | Associated category object | Yes |
| `technologies` | List of technologies used | Yes |
| `project_status` | Current project status (completed/in_progress/maintenance/concept) | Yes |
| `is_featured` | Whether project is featured | Yes |
| `live_demo_url` | Public demo/link URL | Yes |
| `source_code_url` | GitHub/repository URL | Yes |
| `client_name` | Client name (may be internal/confidential) | Yes |
| `seo_title` | SEO title meta tag | Yes |
| `seo_description` | SEO description meta tag | Yes |
| `images` | Gallery images array | Yes |
| `related_projects` | List of related published projects | Yes |
| `completion_date` | Project completion date | Yes |
| `published_at` | When project was published | Yes (internal, may be null) |
| `created_at` | When project was created | Yes (internal) |
| `updated_at` | When project was last updated | Yes (internal) |

## D. Image Handling

### How image URLs are generated

- **Cover image**: Stored as Django `ImageField` on the `Project` model. Upload path: `projects/covers/{year}/{uuid}{extension}`. URL generated via `MEDIA_URL` setting prepended to the file path.
- **Gallery images**: Stored as Django `ImageField` on the `ProjectImage` model. Upload path: `projects/gallery/{year}/{uuid}{extension}`. Serialized via `GalleryImageSerializer`.

### Absolute vs relative URLs

- In development (`DEBUG=True`, `.env` has `MEDIA_BASE_URL=http://127.0.0.1:8002/media/`), image URLs are **absolute**: `http://127.0.0.1:8002/media/projects/covers/...`
- In production, if `MEDIA_BASE_URL` is not set, `MEDIA_URL` defaults to `/media/` (relative). If `USE_S3=True` and S3 bucket is configured, URLs will be absolute CDN/S3 URLs.
- The Corporate Website must use the same `MEDIA_BASE_URL` (or equivalent) to resolve image URLs correctly.

### How images are accessed in development

1. Start the Django development server: `python manage.py runserver 127.0.0.1:8002`
2. Media files are served under `/media/` (or `http://127.0.0.1:8002/media/` when `SERVE_MEDIA=True`).
3. Uploaded project images appear at `http://127.0.0.1:8002/media/projects/covers/...` (cover) and `http://127.0.0.1:8002/media/projects/gallery/...` (gallery).

### Production media hosting requirements

- For production, it is recommended to set `USE_S3=True` and configure AWS S3 credentials, or use a compatible storage service.
- Set `MEDIA_BASE_URL` to the absolute URL where media files are accessible (e.g., `https://cdn.example.com/media/` or an S3 custom domain).
- If `SERVE_MEDIA=False` (production default), the web server (nginx, Apache) must be configured to serve files from `MEDIA_ROOT`.
- The Corporate Website must have network access to the `MEDIA_BASE_URL` to display project images.
- Do not rely on `SERVE_MEDIA=True` in production; it is only suitable for development and small deployments.

## E. Environment Variables

The following environment variables must be configured for the Portfolio backend API:

| Variable | Description | Example / Default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Django secret key for cryptographic signing | Must be set to a strong random value |
| `DJANGO_DEBUG` | Enable debug mode | `True` (development) / `False` (production) |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated list of allowed hosts | `localhost,127.0.0.1` |
| `DJANGO_PORT` | Local/Docker backend listen port | `8002` |
| `CORS_ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins for browser access | `http://localhost:3000,http://localhost:3002,http://127.0.0.1:3002` (dev). **Must include the Corporate Website's origin in production.** |
| `CSRF_TRUSTED_ORIGINS` | Explicit trusted browser origins for CSRF-protected requests | `http://localhost:3000,http://localhost:3002,http://127.0.0.1:3002` (dev) |
| `MEDIA_BASE_URL` | Base URL for media file access (used in API image responses) | `http://127.0.0.1:8002/media/` |
| `POSTGRES_DB` | PostgreSQL database name | `ab_portfolio` |
| `POSTGRES_USER` | PostgreSQL user | `ab_portfolio` |
| `POSTGRES_PASSWORD` | PostgreSQL password | Must be set in production |
| `POSTGRES_HOST` | PostgreSQL host | `localhost` / `127.0.0.1` |
| `POSTGRES_PORT` | PostgreSQL port | `5432` |
| `USE_S3` | Whether to use S3 for media storage | `False` (development). Set `True` for production with S3 configured. |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name (required if `USE_S3=True`) | Must be set |
| `AWS_ACCESS_KEY_ID` | AWS access key ID (required if `USE_S3=True`) | Must be set |
| `AWS_SECRET_ACCESS_KEY` | AWS secret access key (required if `USE_S3=True`) | Must be set |
| `NEXT_PUBLIC_API_BASE_URL` | Base URL the frontend uses to reach the API | `http://127.0.0.1:8002/api/v1` |
| `DJANGO_TIME_ZONE` | Server time zone | `UTC` |

**Important**: The Corporate Website must have its origin whitelisted in the `CORS_ALLOWED_ORIGINS` environment variable. Do not grant unrestricted CORS access (`*`) in production without explicit justification.

## F. Deployment and Networking

### How to start the Portfolio backend locally

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # replace placeholders with real values
python manage.py migrate
python manage.py createsuperuser  # optional, for admin access
python manage.py runserver 127.0.0.1:8002
```

### Which port it uses

- Default: **8002** (as configured in `.env` and `docker-compose.yml`)
- Can be changed via the `DJANGO_PORT` environment variable if needed.

### How the Corporate Website should reach it locally

- The Portfolio backend runs on `http://127.0.0.1:8002/api/v1/public/projects/`
- The Corporate Website (running on e.g., `localhost:3000`) should make `GET` requests to `http://127.0.0.1:8002/api/v1/public/projects/`
- CORS must allow `http://localhost:3000` in `CORS_ALLOWED_ORIGINS`

### How it should reach it in production

- The Portfolio backend is deployed behind a reverse proxy (nginx, Apache, etc.) at its public hostname/port (e.g., `https://api.ab-it-tech.com/api/v1/public/projects/`)
- The Corporate Website should reach the same hostname, possibly on port 443 (HTTPS)
- The `CORS_ALLOWED_ORIGINS` environment variable must contain the Corporate Website's production domain
- The `MEDIA_BASE_URL` must point to the production media location (S3 CDN, etc.)

### Reverse proxy requirements

- A reverse proxy (nginx, Caddy, Apache) is recommended for production to:
  - Terminate HTTPS
  - Forward requests to the Django backend
  - Serve static and media files (or configure S3)
  - Handle domain-based routing
- If `SERVE_MEDIA=True`, Django will serve media files through the proxy. Otherwise, the proxy must handle media file serving.

### HTTPS requirements

- **Required in production**: The Portfolio API should be served over HTTPS. Set `SECURE_SSL_REDIRECT=True` and configure the reverse proxy to terminate TLS.
- **Not required in development**: `DJANGO_DEBUG=True` defaults to `SECURE_SSL_REDIRECT=False`, allowing `http://` in development.
- The JWT authentication uses `Bearer` tokens in the `Authorization` header; these are safe over HTTPS but should not be sent over plain `http://` in production.

## G. Error Responses

### Successful response (GET /api/v1/public/projects/)

```json
{
  "count": 5,
  "next": "http://127.0.0.1:8002/api/v1/public/projects/?page=2",
  "previous": null,
  "results": [...]
}
```

### Empty response (no published projects)

```json
{
  "count": 0,
  "next": null,
  "previous": null,
  "results": []
}
```

### Validation / server error (e.g., malformed filter)

```json
{
  "detail": "Invalid filter parameter."
}
```
(with HTTP 400 Bad Request)

### Unavailable API behavior

If the Portfolio backend is down or the endpoint is unreachable, the Corporate Website should handle the fetch error gracefully (show cached data, display a placeholder, or show an error message to the user). Network errors are not API-level errors and should be handled at the frontend level.

### 404 (project not found)

```json
{
  "detail": "Not found."
}
```
(with HTTP 404 Not Found)
This applies to `GET /api/v1/public/projects/{slug}/` when the slug does not match any published project.

## H. Security

### Public endpoint permissions

- `GET /api/v1/public/projects/` and `GET /api/v1/public/projects/{slug}/` use `AllowAny` permission and empty `authentication_classes`.
- No authentication (JWT, session, or otherwise) is required to retrieve published projects.
- The Corporate Website can consume the endpoint without having an account or credentials on the Portfolio system.

### Publication filtering

- The backend queryset `Project.objects.published()` filters strictly by `publication_status="published"`.
- **Draft** projects (`publication_status="draft"`) are never included in the public API response, even if they have a slug and content.
- **Unpublishing** a project (changing `publication_status` from `published` to `draft`) immediately removes it from the public API on the next request.
- **Republishing** a project (changing `publication_status` from `draft` to `published` via the admin) makes it available again on the next API request.
- The filtering is enforced **backend-only**. Do not rely on frontend filtering for security.

### CORS restrictions

- `CORS_ALLOWED_ORIGINS` must contain the Corporate Website's origin. Default development values are `http://localhost:3000`, `http://localhost:3002`, and `http://127.0.0.1:3002`.
- `CORS_ALLOW_CREDENTIALS` is `False` — JWT tokens are sent in the `Authorization` header, not via cookies.
- `CSRF_TRUSTED_ORIGINS` is separate from CORS and only applies to CSRF-protected requests (which this endpoint does not use).

### Fields intentionally excluded from the public API

The following fields are **never** exposed in the public API response, even for admin views:

- `publication_status` — whether a project is draft/published (internal only)
- `display_order` — internal ordering field (internal only)
- `published_at` — timestamp of when project was published (internal only)
- `created_at` / `updated_at` — internal timestamps (internal only)
- `seo_title` / `seo_description` — internal SEO metadata (may be exposed at discretion, but marked optional in field mapping)
- `client_name` — may contain confidential client information (marked optional; redact or mask in production if needed)
- `problem_statement` / `solution` — internal project details (optional for public display)
- `id` of associated admin/users (internal only)

These fields are available via the admin API at `GET /api/v1/admin/projects/{id}/` (requires staff JWT authentication).