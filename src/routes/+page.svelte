<script lang="ts">
  import CommandInput from '$lib/components/CommandInput.svelte';
  import SecurityBadge from '$lib/components/SecurityBadge.svelte';
  import { sessions, currentSessionId, isExecuting, statusMessage } from '$lib/stores/session';
  import { config } from '$lib/stores/config';
  
  let sessionId: string | null = null;
  
  async function handleSubmit(event: CustomEvent<string>) {
    const command = event.detail;
    
    try {
      // Analyze security first
      const analysis = await window.__TAURI__.invoke('analyze_command_security', { command });
      
      // Initialize session
      const response = await window.__TAURI__.invoke('initialize_session', { userInput: command });
      sessionId = response.session_id;
      currentSessionId.set(sessionId);
      
      console.log('Security Analysis:', analysis);
      console.log('Session created:', response);
    } catch (error) {
      console.error('Error:', error);
      statusMessage.set('Erro ao processar comando: ' + error);
    }
  }
</script>

<svelte:head>
  <title>OmniControl AI - Automação Inteligente</title>
</svelte:head>

<main class="container mx-auto px-4 py-8 max-w-5xl">
  <!-- Header -->
  <header class="text-center mb-12">
    <div class="inline-flex items-center gap-3 mb-4">
      <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 2a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2 2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Z"></path>
          <path d="m4.93 10.93 1.41 1.41"></path>
          <path d="M2 18h2"></path>
          <path d="M20 18h2"></path>
          <path d="m19.07 10.93-1.41 1.41"></path>
          <path d="M22 22a2 2 0 0 1-4 0H6a2 2 0 0 1-4 0v-1a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2Z"></path>
          <circle cx="12" cy="14" r="4"></circle>
        </svg>
      </div>
      <h1 class="text-4xl font-bold bg-gradient-to-r from-primary-600 to-primary-800 bg-clip-text text-transparent">
        OmniControl AI
      </h1>
    </div>
    <p class="text-gray-600 dark:text-gray-300 text-lg max-w-2xl mx-auto">
      Controle seu computador com comandos em linguagem natural. Seguro, inteligente e eficiente.
    </p>
  </header>

  <!-- Command Input -->
  <section class="mb-8">
    <CommandInput on:submit={handleSubmit} />
  </section>

  <!-- Status Message -->
  {#if $statusMessage}
    <div class="mb-6 p-4 rounded-xl bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800">
      <p class="text-blue-800 dark:text-blue-300">{$statusMessage}</p>
    </div>
  {/if}

  <!-- Features Grid -->
  <section class="grid md:grid-cols-3 gap-6 mb-12">
    <div class="p-6 rounded-2xl bg-white dark:bg-gray-800 shadow-sm border border-gray-200 dark:border-gray-700">
      <div class="w-10 h-10 rounded-lg bg-green-100 dark:bg-green-900/30 flex items-center justify-center mb-4">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-green-600 dark:text-green-400">
          <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"></path>
          <path d="m9 12 2 2 4-4"></path>
        </svg>
      </div>
      <h3 class="font-semibold text-lg mb-2">Segurança Avançada</h3>
      <p class="text-gray-600 dark:text-gray-400 text-sm">
        Análise em tempo real de comandos perigosos, detecção de prompt injection e confirmação para ações críticas.
      </p>
    </div>

    <div class="p-6 rounded-2xl bg-white dark:bg-gray-800 shadow-sm border border-gray-200 dark:border-gray-700">
      <div class="w-10 h-10 rounded-lg bg-purple-100 dark:bg-purple-900/30 flex items-center justify-center mb-4">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-purple-600 dark:text-purple-400">
          <path d="M12 2a2 2 0 0 1 2 2v2a2 2 0 0 1-2 2 2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Z"></path>
          <path d="M12 22a2 2 0 0 1-2-2v-2a2 2 0 0 1 2-2 2 2 0 0 1 2 2v2a2 2 0 0 1-2 2Z"></path>
          <path d="M22 12a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2 2 2 0 0 1 2-2h2a2 2 0 0 1 2 2Z"></path>
          <path d="M2 12a2 2 0 0 1 2 2h2a2 2 0 0 1 2-2 2 2 0 0 1-2-2H4a2 2 0 0 1-2 2Z"></path>
          <circle cx="12" cy="12" r="3"></circle>
        </svg>
      </div>
      <h3 class="font-semibold text-lg mb-2">IA Poderosa</h3>
      <p class="text-gray-600 dark:text-gray-400 text-sm">
        Integração com GPT-4, Claude e Gemini para compreensão avançada de comandos complexos.
      </p>
    </div>

    <div class="p-6 rounded-2xl bg-white dark:bg-gray-800 shadow-sm border border-gray-200 dark:border-gray-700">
      <div class="w-10 h-10 rounded-lg bg-orange-100 dark:bg-orange-900/30 flex items-center justify-center mb-4">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-orange-600 dark:text-orange-400">
          <rect width="18" height="12" x="3" y="3" rx="2"></rect>
          <path d="M12 8v4"></path>
          <path d="M10 10h4"></path>
        </svg>
      </div>
      <h3 class="font-semibold text-lg mb-2">Interface Moderna</h3>
      <p class="text-gray-600 dark:text-gray-400 text-sm">
        Aplicativo desktop nativo com Tauri v2, SvelteKit e TailwindCSS para performance máxima.
      </p>
    </div>
  </section>

  <!-- Security Info -->
  <section class="p-6 rounded-2xl bg-white dark:bg-gray-800 shadow-sm border border-gray-200 dark:border-gray-700">
    <h2 class="text-xl font-semibold mb-4 flex items-center gap-2">
      <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-primary-600">
        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"></path>
      </svg>
      Sistema de Segurança
    </h2>
    <div class="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-700/50">
        <div class="text-2xl font-bold text-green-600">40+</div>
        <div class="text-sm text-gray-600 dark:text-gray-400">Comandos Bloqueados</div>
      </div>
      <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-700/50">
        <div class="text-2xl font-bold text-blue-600">12</div>
        <div class="text-sm text-gray-600 dark:text-gray-400">Padrões Regex</div>
      </div>
      <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-700/50">
        <div class="text-2xl font-bold text-purple-600">5</div>
        <div class="text-sm text-gray-600 dark:text-gray-400">Detecção Injection</div>
      </div>
      <div class="text-center p-4 rounded-xl bg-gray-50 dark:bg-gray-700/50">
        <div class="text-2xl font-bold text-orange-600">6</div>
        <div class="text-sm text-gray-600 dark:text-gray-400">Categorias</div>
      </div>
    </div>
  </section>
</main>
