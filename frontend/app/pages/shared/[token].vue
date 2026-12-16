<script setup lang="ts">
import MarkdownIt from 'markdown-it';
import taskLists from 'markdown-it-task-lists';

const route = useRoute();
const runtimeConfig = useRuntimeConfig();
const markdown = new MarkdownIt({ html: false, breaks: true, linkify: false }).use(taskLists, { label: true });
const token = String(route.params.token || '');
const { data, error } = await useFetch<{ title: string; messages: Array<{ id: string; role: 'user' | 'assistant'; content: string }> }>(
  `${runtimeConfig.public.apiBase}/shared/${encodeURIComponent(token)}`
);
</script>

<template>
  <main class="shared-chat">
    <h1>{{ data?.title || 'Percakapan Aether' }}</h1>
    <p v-if="error" class="shared-error">Tautan tidak tersedia atau sudah dicabut.</p>
    <article v-for="message in data?.messages || []" :key="message.id" :class="message.role">
      <strong>{{ message.role === 'assistant' ? 'Aether' : 'Kamu' }}</strong>
      <div v-html="markdown.render(message.content)" />
    </article>
  </main>
</template>

<style scoped>
.shared-chat { max-width: 860px; margin: 0 auto; padding: 48px 20px; color: #2f3832; }
.shared-chat h1 { margin-bottom: 24px; }
.shared-chat article { margin: 12px 0; padding: 16px; border: 1px solid #dde1da; border-radius: 12px; }
.shared-chat article.assistant { background: #f4f7f2; }
.shared-chat strong { display: block; margin-bottom: 8px; }
.shared-error { color: #a43d43; }
</style>
