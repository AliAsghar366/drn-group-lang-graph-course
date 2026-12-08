"""Exercise — add a route GET /threads/{thread_id}/last that returns {"reply": <last AI message>}.
Requirements: same X-API-Key protection as the other routes; 404 if the thread has no messages.
Hint: app.state.graph.aget_state(config).values["messages"]; add the route inside create_app (or write add_last_route(app, settings))."""
