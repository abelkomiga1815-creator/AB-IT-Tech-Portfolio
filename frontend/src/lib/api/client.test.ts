import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, apiBaseUrl, request } from "./client";
import { getAccessToken, setTokens } from "./tokens";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}

describe("api client", () => {
  const fetchMock = vi.fn();

  beforeEach(() => {
    window.localStorage.clear();
    vi.stubGlobal("fetch", fetchMock);
    fetchMock.mockReset();
  });
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it("defaults to the isolated local backend port", () => {
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
    expect(apiBaseUrl()).toBe("http://127.0.0.1:8002/api/v1");
  });

  it("returns parsed JSON and builds the query string", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ ok: true }));
    const data = await request<{ ok: boolean }>("/projects/", { query: { page: 2, search: "", category: "web" } });
    expect(data).toEqual({ ok: true });
    const url = fetchMock.mock.calls[0][0] as string;
    expect(url).toContain("/projects/?");
    expect(url).toContain("page=2");
    expect(url).toContain("category=web");
    expect(url).not.toContain("search=");
  });

  it("throws ApiError with the server's detail message", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ detail: "Nope" }, 403));
    await expect(request("/admin/dashboard/")).rejects.toMatchObject({ name: "ApiError", status: 403, message: "Nope" });
  });

  it("preserves invalid-credential errors instead of showing a connection error", async () => {
    fetchMock.mockResolvedValueOnce(jsonResponse({ detail: "No active account found with the given credentials" }, 401));
    await expect(request("/auth/login/", { method: "POST", body: { username: "abel", password: "wrong" } }))
      .rejects.toMatchObject({
        name: "ApiError",
        status: 401,
        message: "No active account found with the given credentials",
      });
  });

  it("turns network failures into a friendly ApiError", async () => {
    fetchMock.mockRejectedValueOnce(new TypeError("fetch failed"));
    const error = await request("/projects/").catch((e) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({
      status: 0,
      message: "Cannot reach the server. Check your connection and try again.",
    });
  });

  it("refreshes the access token once on 401 and retries", async () => {
    setTokens("old-access", "refresh-token");
    fetchMock
      .mockResolvedValueOnce(jsonResponse({ detail: "expired" }, 401))
      .mockResolvedValueOnce(jsonResponse({ access: "new-access", refresh: "new-refresh" }))
      .mockResolvedValueOnce(jsonResponse({ stats: {} }));
    const data = await request("/admin/dashboard/", { auth: true });
    expect(data).toEqual({ stats: {} });
    expect(getAccessToken()).toBe("new-access");
    expect(fetchMock).toHaveBeenCalledTimes(3);
    const retryHeaders = fetchMock.mock.calls[2][1].headers as Record<string, string>;
    expect(retryHeaders.Authorization).toBe("Bearer new-access");
  });

  it("clears tokens and signals logout when refresh fails", async () => {
    setTokens("old", "bad-refresh");
    const onExpired = vi.fn();
    window.addEventListener("abit:auth-expired", onExpired);
    fetchMock.mockResolvedValueOnce(jsonResponse({}, 401)).mockResolvedValueOnce(jsonResponse({}, 401)).mockResolvedValueOnce(jsonResponse({}, 401));
    await expect(request("/admin/dashboard/", { auth: true })).rejects.toBeInstanceOf(ApiError);
    expect(getAccessToken()).toBeNull();
    expect(onExpired).toHaveBeenCalled();
    window.removeEventListener("abit:auth-expired", onExpired);
  });
});
