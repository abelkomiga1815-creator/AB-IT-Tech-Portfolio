from django.core.cache import cache
from django.test import override_settings

from core.testing import PASSWORD, BaseAPITestCase, client_for, create_admin, create_regular_user

API = "/api/v1"


class AuthenticationTests(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        self.admin = create_admin()

    def login(self, username="admin", password=PASSWORD, **extra):
        return self.client.post(
            f"{API}/auth/login/",
            {"username": username, "password": password},
            format="json",
            **extra,
        )

    def test_admin_can_login_and_receives_tokens(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["username"], "admin")

    def test_existing_case_sensitive_superuser_names_can_login(self):
        User = self.admin.__class__
        for username in ("abel", "Abel"):
            User.objects.create_superuser(
                username=username,
                email=f"{username}@example.com",
                password=PASSWORD,
            )

        for username in ("abel", "Abel"):
            with self.subTest(username=username):
                response = self.login(username=username)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["user"]["username"], username)

    def test_local_frontend_dev_port_is_allowed_by_cors(self):
        for origin in ("http://localhost:3002", "http://127.0.0.1:3002"):
            with self.subTest(origin=origin):
                response = self.client.options(
                    f"{API}/auth/login/",
                    HTTP_ORIGIN=origin,
                    HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
                    HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response["Access-Control-Allow-Origin"], origin)

    def test_wrong_password_is_rejected(self):
        self.assertEqual(self.login(password="nope").status_code, 401)

    def test_non_staff_user_cannot_login(self):
        create_regular_user()
        self.assertEqual(self.login("visitor").status_code, 401)

    def test_me_requires_authentication(self):
        self.assertEqual(self.client.get(f"{API}/auth/me/").status_code, 401)

    def test_me_returns_profile_with_valid_token(self):
        access = self.login().data["access"]
        response = self.client.get(f"{API}/auth/me/", HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "admin@example.com")

    def test_me_forbidden_for_non_staff(self):
        response = client_for(create_regular_user()).get(f"{API}/auth/me/")
        self.assertEqual(response.status_code, 403)

    def test_refresh_returns_new_access_token(self):
        refresh = self.login().data["refresh"]
        response = self.client.post(f"{API}/auth/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_logout_blacklists_refresh_token(self):
        refresh = self.login().data["refresh"]
        self.assertEqual(self.client.post(f"{API}/auth/logout/", {"refresh": refresh}, format="json").status_code, 204)
        again = self.client.post(f"{API}/auth/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(again.status_code, 401)

    def test_logout_with_garbage_token_is_bad_request(self):
        response = self.client.post(f"{API}/auth/logout/", {"refresh": "garbage"}, format="json")
        self.assertEqual(response.status_code, 400)

    def test_login_is_rate_limited(self):
        statuses = [self.login(password="wrong").status_code for _ in range(6)]
        self.assertEqual(statuses[:5], [401] * 5)
        self.assertEqual(statuses[5], 429)

    def test_login_throttle_returns_retry_after_and_resets(self):
        responses = [self.login(password="wrong") for _ in range(6)]
        self.assertEqual([r.status_code for r in responses[:5]], [401] * 5)
        self.assertEqual(responses[5].status_code, 429)
        self.assertIn("Retry-After", responses[5].headers)
        # Clearing the throttle cache simulates the retry window elapsing.
        cache.clear()
        response = self.login(password="wrong")
        self.assertEqual(response.status_code, 401)

    def test_login_throttle_is_keyed_by_ip(self):
        ip_a = "1.2.3.4"
        ip_b = "5.6.7.8"
        for _ in range(5):
            self.assertEqual(
                self.login(password="wrong", HTTP_X_FORWARDED_FOR=ip_a).status_code,
                401,
            )
        # IP A hits the limit on the 6th attempt.
        self.assertEqual(
            self.login(password="wrong", HTTP_X_FORWARDED_FOR=ip_a).status_code,
            429,
        )
        # IP B has its own bucket and is not yet throttled.
        self.assertEqual(
            self.login(password="wrong", HTTP_X_FORWARDED_FOR=ip_b).status_code,
            401,
        )

    def test_passwords_are_hashed(self):
        self.assertNotEqual(self.admin.password, PASSWORD)
        self.assertTrue(self.admin.check_password(PASSWORD))


class AdminAccessControlTests(BaseAPITestCase):
    PROTECTED = [
        ("get", f"{API}/admin/projects/"),
        ("post", f"{API}/admin/projects/"),
        ("get", f"{API}/admin/categories/"),
        ("post", f"{API}/admin/categories/"),
        ("get", f"{API}/admin/dashboard/"),
        ("post", f"{API}/admin/projects/reorder/"),
    ]

    def test_anonymous_requests_are_rejected(self):
        for method, url in self.PROTECTED:
            response = getattr(self.client, method)(url, {}, format="json")
            self.assertEqual(response.status_code, 401, f"{method.upper()} {url}")

    def test_non_staff_requests_are_forbidden(self):
        client = client_for(create_regular_user())
        for method, url in self.PROTECTED:
            response = getattr(client, method)(url, {}, format="json")
            self.assertEqual(response.status_code, 403, f"{method.upper()} {url}")

    def test_staff_can_access(self):
        client = client_for(create_admin())
        self.assertEqual(client.get(f"{API}/admin/dashboard/").status_code, 200)

    def test_deactivated_admin_token_is_rejected(self):
        admin = create_admin("temp")
        access = self.client.post(f"{API}/auth/login/", {"username": "temp", "password": PASSWORD}, format="json").data["access"]
        admin.is_active = False
        admin.save()
        response = self.client.get(f"{API}/admin/dashboard/", HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(response.status_code, 401)
