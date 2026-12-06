/* SPDX-License-Identifier: Apache-2.0 */
/* Realce do painel: tudo aqui é opcional. Sem este arquivo (ou com o script bloqueado) cada tela funciona igual,
   porque o tema, o idioma, a busca e a ordem da lista têm resposta no servidor. Nada é inline e nada vai a outro
   endereço: a CSP só aceita script do próprio painel. */
(() => {
  'use strict';
  const raiz = document.documentElement;
  const guarda = {
    ler(chave) { try { return localStorage.getItem(chave); } catch { return null; } },
    gravar(chave, valor) { try { localStorage.setItem(chave, valor); } catch { /* sem armazenamento */ } },
  };

  /* Qualidade: o movimento do circuito só liga em Chromium de máquina capaz e sem pedido de menos transparência. */
  const marcas = (navigator.userAgentData && navigator.userAgentData.brands) || [];
  const chromium = marcas.some((m) => /Chromium/.test(m.brand));
  const fraca = (navigator.hardwareConcurrency || 4) < 4 || (navigator.deviceMemory || 8) < 4;
  const reduzido = matchMedia('(prefers-reduced-transparency: reduce)').matches || matchMedia('(prefers-contrast: more)').matches
    || matchMedia('(prefers-reduced-motion: reduce)').matches;
  raiz.dataset.qualidade = chromium && !fraca && !reduzido ? 'alta' : 'base';

  /* Sem animação enquanto a página se arruma. */
  raiz.classList.add('sem-transicao');
  requestAnimationFrame(() => requestAnimationFrame(() => raiz.classList.remove('sem-transicao')));

  /* Tema: o clique troca na hora e o formulário segue do jeito normal (POST com o csrf, que grava o cookie e volta à
     mesma tela). Sem fetch: a CSP não abre connect-src. */
  const desenhoDoTema = { claro: '#i-sol', escuro: '#i-lua', auto: '#i-sistema' };
  document.addEventListener('submit', (evento) => {
    const form = evento.target;
    if (!(form instanceof HTMLFormElement) || !form.classList.contains('tema')) return;
    const valor = evento.submitter && evento.submitter.value;
    if (!valor) return;
    if (valor === 'claro' || valor === 'escuro') raiz.dataset.tema = valor; else delete raiz.dataset.tema;
    document.querySelectorAll('form.tema button').forEach((b) => b.setAttribute('aria-pressed', String(b.value === valor)));
    const uso = document.querySelector('#b-tema use');
    if (uso) uso.setAttribute('href', desenhoDoTema[valor] || '#i-sistema');
  });

  /* Barra lateral: lembra se estava recolhida. */
  const caixa = document.getElementById('recolher');
  if (caixa) {
    if (guarda.ler('allsafe-nav') === 'recolhida') caixa.checked = true;
    caixa.addEventListener('change', () => {
      guarda.gravar('allsafe-nav', caixa.checked ? 'recolhida' : 'aberta');
      document.body.classList.add('anima-nav');
      setTimeout(() => document.body.classList.remove('anima-nav'), 1000);
    });
  }

  /* Seleção de linha, como na lista do Finder. */
  document.querySelectorAll('[data-selecionavel] tbody tr').forEach((linha) => {
    linha.addEventListener('click', (evento) => {
      if (evento.target.closest('a, button, input, summary, form')) return;
      linha.closest('tbody').querySelectorAll('tr.sel').forEach((outra) => { if (outra !== linha) outra.classList.remove('sel'); });
      linha.classList.toggle('sel');
    });
  });

  /* Busca da barra de cima: filtra na hora o que a tela já lista; Enter pede a resposta completa ao servidor. Se nada
     combina, as linhas ficam (esmaecidas) e o servidor diz o que achou ao enviar. */
  const campo = document.querySelector('.capsula.busca input[name="q"]');
  const area = document.querySelector('[data-resultados]');
  if (campo && area) {
    const linhas = [...area.querySelectorAll('[data-busca]')];
    const limpa = (texto) => texto.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
    const filtra = () => {
      const alvo = limpa(campo.value.trim());
      const bate = linhas.map((linha) => !alvo || limpa(linha.dataset.busca || linha.textContent).includes(alvo));
      const achou = bate.some(Boolean);
      linhas.forEach((linha, i) => { linha.hidden = achou ? !bate[i] : false; });
      area.classList.toggle('sem-resultado', alvo !== '' && !achou);
    };
    if (linhas.length) campo.addEventListener('input', filtra);
  }
})();
