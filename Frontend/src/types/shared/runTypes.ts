/** One step a run reports while it works (the "Agent progress" list). */
export type AgentEvent = {
  type: string;
  message: string;
  timestamp?: string;
};

/** Where a request-driven tab is in its life: nothing yet, working, done, or failed. */
export type RunStatus = "idle" | "running" | "success" | "error";
