export type ChatResponse = {
  response: string;
  conversation_id: string;
};

export type ChatMessage = {
  id?: number;
  conversation_id: string;
  role: 'human' | 'ai';
  content: string;
  created_at: string;
};

const BASE_URL = 'http://127.0.0.1:8000';

export async function sendMessage(message: string, conversationId?: string): Promise<ChatResponse> {
  const res = await fetch(`${BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getConversation(conversationId: string): Promise<{conversation_id: string; messages: ChatMessage[]}> {
  const res = await fetch(`${BASE_URL}/api/conversations/${conversationId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}