import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/api/review-batch")({
  server: {
    handlers: {
      POST: async ({ request }) => {
        const { handleBatch } = await import("@/lib/review-batch.server");
        return handleBatch(
          request,
          async (args) => {
            const { createExternalAdminClient } =
              await import("@/lib/external-database-admin.server");
            const db = createExternalAdminClient();
            // The generated database types predate the external review migrations.
            const { data, error } = await db.rpc("review_batch" as never, args as never);
            return { data, error };
          },
          {
            agent: process.env.REVIEW_AGENT_TOKEN,
            github: process.env.REVIEW_APPROVAL_TOKEN,
            browserApproval: process.env.REVIEW_BROWSER_APPROVAL === "true",
          },
        );
      },
    },
  },
});
