import { apiClient } from '../api/client';

/**
 * Open the conversation with a collector: start it, or find the existing one.
 *
 * `POST /conversations` returns 409 when the two users already have a conversation
 * (BR-12); the web app then opens that conversation instead of a new one (US-05).
 *
 * @param {string} username - The other collector
 * @returns {Promise<number>} The id of the conversation
 */
export async function openConversationWith(username) {
  try {
    const conversation = await apiClient.startConversation(username);
    return conversation.id;
  } catch (err) {
    if (err?.status !== 409) throw err;
    const conversations = await apiClient.listConversations();
    const existing = conversations.find((c) => c.otherUser === username);
    if (!existing) throw err;
    return existing.id;
  }
}

/** Seconds between two refreshes of the messages (polling, technical debt TD-2). */
export const MESSAGE_REFRESH_MS = 10000;

/** "17 Dec, 14:05" in the user's locale and time zone. */
export function formatSentAt(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return '';
  return date.toLocaleString(undefined, {
    day: 'numeric',
    month: 'short',
    hour: '2-digit',
    minute: '2-digit',
  });
}
