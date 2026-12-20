const supportChatUrl = "/api/v1/support/chat";

interface SupportChatResponse {
  reply: string;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

export async function sendSupportMessage(message: string): Promise<string> {
  const response = await fetch(supportChatUrl, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });

  let result: unknown;
  try {
    result = await response.json();
  } catch {
    if (!response.ok) {
      throw new Error(`Support service returned HTTP ${response.status}.`);
    }
    throw new Error("Support service returned an invalid response.");
  }

  if (!response.ok) {
    if (response.status === 503) {
      throw new Error(
        "Support is temporarily unavailable. Please try again in a moment.",
      );
    }
    throw new Error(
      isRecord(result) && typeof result.detail === "string"
        ? result.detail
        : `Support service returned HTTP ${response.status}.`,
    );
  }

  if (!isRecord(result) || typeof result.reply !== "string") {
    throw new Error("Support service returned an invalid response.");
  }

  const supportResponse: SupportChatResponse = { reply: result.reply };
  return supportResponse.reply;
}