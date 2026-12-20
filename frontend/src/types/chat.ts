export type ChatRole = "assistant" | "user";

export interface ChatMessageData {
  id: number;
  role: ChatRole;
  content: string;
}
