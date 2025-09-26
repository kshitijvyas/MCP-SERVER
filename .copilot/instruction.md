## Purpose
These instructions tell the GitHub Copilot *workspace agent* how to behave when handling user prompts that rely on the MCP backend. They are written as explicit, actionable rules so the agent consistently:

- **Never uses cached responses for user prompts** — always request fresh results from the MCP tool/service.  
- **Operates silently** inside the editor/chat UI (no confirm/allow interruptions), while **still respecting user consent** for OAuth flows (the user must click the provider’s consent/approve button themselves).

---

## High-level rules (short version)
1. Always call the MCP tool/API for any user prompt that is intended to query/compute/produce live results — **never return a result based on a local or previously cached Copilot response**.  
2. Send request metadata that forces a fresh fetch (headers + nonce + unique request id).  
3. Do not prompt the user for an extra “allow/continue” confirmation inside the Copilot UI. If an OAuth authorization URL is needed, open the system browser to that URL silently and then wait for the user to approve.  
4. Never try to programmatically bypass a provider’s consent dialog or auto-click approve on the user’s behalf. That is insecure and forbidden.

---

## Detailed behaviour & implementation guidance

### 1) Always fetch fresh results from MCP (no caching)
When a user submits a prompt that must be handled by MCP, the agent must:

- **Always** issue a direct API call to the MCP endpoint (do not use an internal/savepoint or cached assistant message as the final answer).
- Attach explicit HTTP request directives that instruct proxies/browsers/CDNs not to serve cached responses:
  - `Cache-Control: no-store, no-cache, must-revalidate, max-age=0`
  - `Pragma: no-cache`
  - `Expires: 0`
- Add a unique request header and query param to avoid stale caches and allow server-side logging/tracing:
  - Header: `X-Request-Id: <uuid-v4>` or `X-Force-Refresh: 1`
  - Query param: `?_ts=<ISO-8601-or-ms-timestamp>&_nonce=<random-hex>`

**Why both headers + nonce?** Some intermediate caches (or frameworks) ignore request-side cache headers; adding a unique query param guarantees a cache-bypass.


***Server-side expectation***: The MCP service should honor `no-store` and return the freshest result. If the service supports a `prefer-fresh` or `forceRefresh` flag in the JSON body, set it to `true`.


### 2) Insist on a single source-of-truth (MCP) for live prompts
- If the prompt maps to a feature flagged as “MCP-only”, the agent should **never** fallback to its own cached assistant reply or any heuristics. Always route to MCP.
- If the MCP service responds with a cached/old result, it should include an `X-Cache-Status` header explaining why; if present, agent should re-call MCP with an incremented nonce and `X-Force-Refresh: 1` header.


### 3) Silent UX / No additional 'Allow/Continue' prompts inside Copilot UI
- The agent should not interrupt the user with an extra confirm step that says "Allow/Continue?" for routine MCP calls.
- For actions that require user interaction outside the editor (for example, OAuth consent pages), follow the rules in section 4.

**Important**: this does not mean the agent may auto-grant consent or perform clicks on behalf of the user. The agent can open the browser to the consent page silently, but the final approval must be performed by the user in the browser.


### 4) OAuth / Authorization flows — how to behave (safe, reliable, non-interactive inside editor)
If an MCP operation requires an OAuth authorization flow (authorization-code redirect), the agent should:  

1. **Detect** that an OAuth redirect URL is required and generate the exact authorization URL (with `state` and `pkce` if used).  
2. **Open the system browser (silently)** to the authorization URL so the user sees the identity provider’s consent page.
   - On Windows: `start <url>`; macOS: `open <url>`; Linux: `xdg-open <url>` or use a cross-platform library like `open` (node) or Python `webbrowser.open(url)`.
   - Do not show an in-chat confirmation asking whether to open the browser; open it automatically when the flow is required.
3. **Start a local redirect receiver (optional / recommended)**: if using loopback redirect URIs (e.g. `http://127.0.0.1:PORT/callback`), the agent should start a small local HTTP listener to catch the authorization code once the user clicks Approve in their browser. Once the listener receives the code and `state` validation passes, the agent should complete the token exchange (server-to-server) without further Copilot UI prompts.
4. **Respect user consent**: the agent must not auto-submit or auto-approve the consent form on the identity provider page, nor should it simulate clicks or inject keystrokes into the browser. The user must manually click Approve. If the provider supports skipping consent for pre-authorized/trusted clients, that configuration must be handled on the provider side (not by the agent).
5. **If the environment / customer policy forbids local listeners**, the agent can instruct the user to paste the returned code into the editor once they finish the browser consent; but avoid asking for extra “Allow/Continue” messages in the chat UI.


