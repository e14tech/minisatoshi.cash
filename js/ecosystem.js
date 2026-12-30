document.addEventListener('DOMContentLoaded', function () {
  const BATCH_SIZE = 30;
  const searchInput = document.getElementById('searchInput');
  const filterButtons = document.querySelectorAll('[data-filter]');
  const cardContainer = document.getElementById('cardContainer');
  const copyButton = document.querySelector('.input-group .btn-outline-secondary');
  const loadSentinel = document.getElementById('cardLoadSentinel');

  let msnry;
  let layoutQueued = false;
  let allCards = [];
  let visibleCards = [];
  let renderedCount = 0;
  let currentFilter = 'all';
  let currentQuery = '';

  function isInHeaders(headers, filter) {
    return headers
      .split(',')
      .map((h) => h.trim().toLowerCase())
      .includes(filter.toLowerCase());
  }

  function updateLayout() {
    if (!msnry && window.Masonry) {
      msnry = new Masonry(cardContainer, {
        itemSelector: '.col',
        percentPosition: true,
      });
    }
    if (msnry) {
      cardContainer.offsetHeight;
      msnry.layout();
    }
  }

  function queueLayout() {
    if (layoutQueued) return;
    layoutQueued = true;
    requestAnimationFrame(function () {
      layoutQueued = false;
      updateLayout();
    });
  }

  function watchCardImages(root) {
    (root || cardContainer).querySelectorAll('img').forEach(function (img) {
      if (img.complete && img.naturalWidth > 0) return;
      img.addEventListener('load', queueLayout);
      img.addEventListener('error', queueLayout);
    });
  }

  function cardTags(card) {
    return (card.tags || []).join(', ');
  }

  function cardSearchText(card) {
    const parts = [
      card.header || '',
      card.credit || '',
      card.name || '',
      card.description || '',
    ];
    if (card.extraHtml) {
      parts.push(card.extraHtml.replace(/<[^>]+>/g, ' '));
    }
    if (card.primary && card.primary.label) {
      parts.push(card.primary.label);
    }
    return parts.join(' ').toLowerCase();
  }

  function cardMatches(card) {
    if (card.active === false) return false;
    if (currentQuery) {
      const query = currentQuery.toLowerCase();
      return cardSearchText(card).includes(query) || cardTags(card).toLowerCase().includes(query);
    }
    if (currentFilter && currentFilter !== 'all') {
      return isInHeaders(cardTags(card), currentFilter);
    }
    return true;
  }

  function currentTheme() {
    return document.documentElement.getAttribute('data-bs-theme');
  }

  function logoSrc(logo) {
    if (logo.srcLight || logo.srcDark) {
      return currentTheme() === 'dark' ? (logo.srcDark || logo.srcLight) : (logo.srcLight || logo.srcDark);
    }
    return logo.src;
  }

  function createCardElement(card) {
    const col = document.createElement('div');
    col.className = 'col mb-4';

    const cardEl = document.createElement('div');
    cardEl.className = 'card';
    cardEl.setAttribute('data-header', cardTags(card));
    cardEl.setAttribute('data-card-id', card.id);

    const header = document.createElement('div');
    if (card.headerFlex || card.credit) {
      header.className = 'card-header d-flex justify-content-between align-items-center';
      const label = document.createElement('div');
      label.className = 'fs-6';
      label.textContent = card.header;
      header.appendChild(label);
      if (card.credit) {
        const badge = document.createElement('button');
        badge.className = 'btn btn-sm btn-outline-primary fs-7';
        badge.disabled = true;
        badge.textContent = card.credit;
        header.appendChild(badge);
      }
    } else {
      header.className = 'card-header fs-6';
      header.textContent = card.header;
    }
    cardEl.appendChild(header);

    const body = document.createElement('div');
    body.className = 'card-body text-center text-sm-start';

    const row = document.createElement('div');
    row.className = card.rowClass || 'd-flex flex-sm-row flex-column justify-content-between p-md-1';

    const logo = card.logo || {};
    const img = document.createElement('img');
    const src = logoSrc(logo);
    if (src) img.src = src;
    img.alt = logo.alt || (card.name + ' logo');
    img.className = logo.className || 'card-img-standard me-sm-3 mb-3 mb-sm-0';
    if (logo.width) img.width = logo.width;
    if (logo.height) img.height = logo.height;
    img.loading = 'lazy';
    if (logo.id) img.id = logo.id;
    if (logo.srcLight) img.setAttribute('data-src-light', logo.srcLight);
    if (logo.srcDark) img.setAttribute('data-src-dark', logo.srcDark);
    row.appendChild(img);

    const textWrap = document.createElement('div');
    textWrap.className = card.textWrapClass || 'flex-grow-1';

    const title = document.createElement('h4');
    title.className = card.titleClass || 'text-break';
    if (card.nameHtml) {
      title.innerHTML = card.nameHtml;
    } else {
      title.textContent = card.name;
    }
    textWrap.appendChild(title);

    if (card.descriptionHtml || card.description) {
      const desc = document.createElement('p');
      desc.className = 'mb-0 fs-6';
      if (card.descriptionHtml) {
        desc.innerHTML = card.descriptionHtml;
      } else {
        desc.textContent = card.description;
      }
      textWrap.appendChild(desc);
    }

    if (card.extraHtml) {
      const extra = document.createElement('div');
      extra.innerHTML = card.extraHtml;
      while (extra.firstChild) {
        textWrap.appendChild(extra.firstChild);
      }
    }

    row.appendChild(textWrap);

    if (card.primary && card.primary.href) {
      const primary = document.createElement('a');
      primary.href = card.primary.href;
      primary.className = card.primary.className || 'btn btn-lg btn-primary align-self-center ms-sm-3 mt-3 mt-sm-0';
      primary.setAttribute('aria-label', card.primary.ariaLabel || 'Primary link');
      if (card.primary.icon) {
        const icon = document.createElement('i');
        icon.className = card.primary.icon;
        primary.appendChild(icon);
      } else {
        primary.textContent = card.primary.label || 'Visit';
      }
      row.appendChild(primary);
    }

    body.appendChild(row);
    cardEl.appendChild(body);

    if (card.links && card.links.length) {
      const footer = document.createElement('div');
      footer.className = 'card-footer';
      card.links.forEach(function (link) {
        const anchor = document.createElement('a');
        anchor.href = link.href;
        anchor.className = link.className || 'fs-5r text-secondary me-2';
        if (link.ariaLabel) anchor.setAttribute('aria-label', link.ariaLabel);
        if (link.icon) {
          const icon = document.createElement('i');
          icon.className = link.icon;
          anchor.appendChild(icon);
        }
        footer.appendChild(anchor);
      });
      cardEl.appendChild(footer);
    }

    col.appendChild(cardEl);
    return col;
  }

  function resetRenderedCards() {
    cardContainer.querySelectorAll('.col.mb-4').forEach(function (col) {
      col.remove();
    });
    renderedCount = 0;
    if (msnry) {
      msnry.reloadItems();
    }
  }

  function renderNextBatch() {
    if (renderedCount >= visibleCards.length) {
      updateLayout();
      return;
    }
    const nextCards = visibleCards.slice(renderedCount, renderedCount + BATCH_SIZE);
    const fragment = document.createDocumentFragment();
    const newCols = [];
    nextCards.forEach(function (card) {
      const col = createCardElement(card);
      fragment.appendChild(col);
      newCols.push(col);
    });
    cardContainer.appendChild(fragment);
    renderedCount += nextCards.length;
    watchCardImages(cardContainer);
    swapImage();
    if (msnry) {
      msnry.appended(newCols);
    }
    updateLayout();
  }

  function applyVisibleCards() {
    visibleCards = allCards.filter(cardMatches);
    resetRenderedCards();
    renderNextBatch();
    // Keep filling if the first batch does not reach the sentinel.
    while (renderedCount < visibleCards.length && loadSentinel) {
      const rect = loadSentinel.getBoundingClientRect();
      if (rect.top > window.innerHeight + 200) break;
      renderNextBatch();
    }
  }

  function filterCards(filter) {
    currentFilter = filter || 'all';
    currentQuery = '';
    applyVisibleCards();
  }

  function performSearch(query) {
    currentQuery = query || '';
    currentFilter = 'all';
    applyVisibleCards();
  }

  function swapImage() {
    const theme = currentTheme();
    cardContainer.querySelectorAll('img[data-src-light], img[data-src-dark]').forEach(function (img) {
      const srcAttribute = theme === 'dark' ? 'data-src-dark' : 'data-src-light';
      const src = img.getAttribute(srcAttribute);
      if (src && img.getAttribute('src') !== src) {
        img.src = src;
      }
    });
  }

  function setActiveFilterButton(filter) {
    filterButtons.forEach(function (btn) {
      btn.classList.toggle('active', btn.getAttribute('data-filter') === filter);
    });
  }

  searchInput.addEventListener('keyup', function () {
    filterButtons.forEach(function (btn) {
      btn.classList.remove('active');
    });
    performSearch(this.value);
  });

  filterButtons.forEach(function (button) {
    button.addEventListener('click', function () {
      const filter = this.getAttribute('data-filter');
      searchInput.value = '';
      filterCards(filter);
      setActiveFilterButton(filter);
    });
  });

  if (copyButton) {
    const tooltip = new bootstrap.Tooltip(copyButton, {
      title: 'Share query',
      trigger: 'manual',
    });

    copyButton.addEventListener('click', function () {
      const query = searchInput.value.trim();
      const currentUrl = new URL(window.location.href);
      currentUrl.search = '';
      currentUrl.searchParams.set('query', encodeURIComponent(query));
      const url = currentUrl.href;

      const tempInput = document.createElement('input');
      tempInput.value = url;
      document.body.appendChild(tempInput);
      tempInput.select();
      document.execCommand('copy');
      document.body.removeChild(tempInput);

      tooltip.setContent({ '.tooltip-inner': 'URL Copied!' });
      tooltip.show();
      setTimeout(function () {
        tooltip.setContent({ '.tooltip-inner': 'Share query' });
        tooltip.hide();
      }, 1500);
    });
  }

  if (loadSentinel && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          renderNextBatch();
        }
      });
    }, { rootMargin: '400px 0px' });
    observer.observe(loadSentinel);
  } else {
    window.addEventListener('scroll', function () {
      if (!loadSentinel) return;
      const rect = loadSentinel.getBoundingClientRect();
      if (rect.top < window.innerHeight + 400) {
        renderNextBatch();
      }
    });
  }

  const themeObserver = new MutationObserver(swapImage);
  themeObserver.observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['data-bs-theme'],
  });

  window.addEventListener('load', updateLayout);

  fetch('data/ecosystem.json')
    .then(function (response) {
      if (!response.ok) {
        throw new Error('Failed to load ecosystem data');
      }
      return response.json();
    })
    .then(function (payload) {
      allCards = Array.isArray(payload.cards) ? payload.cards : [];
      const urlParams = new URLSearchParams(window.location.search);
      const query = urlParams.get('query');
      const filter = urlParams.get('filter');
      if (query) {
        searchInput.value = query;
        performSearch(query);
      } else if (filter) {
        setActiveFilterButton(filter);
        filterCards(filter);
      } else {
        setActiveFilterButton('all');
        filterCards('all');
      }
    })
    .catch(function (error) {
      console.error(error);
      const message = document.createElement('p');
      message.className = 'text-center text-danger';
      message.textContent = 'The ecosystem cards could not be loaded. Please refresh the page.';
      cardContainer.appendChild(message);
    });
});
