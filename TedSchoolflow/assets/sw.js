// Service Worker для SchoolFlow v4.0
// Обеспечивает работу в офлайне и кэширование

const CACHE_NAME = 'schoolflow-v4-' + new Date().getTime();
const urlsToCache = [
    '/',
    '/TedSchoolflow.html',
    '/css/styles.css',
    '/js/script.js',
    'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
    'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Nunito:wght@400;600;700;800&family=Orbitron:wght@400;700;900&display=swap'
];

// Installation - Cache essential files
self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME)
        .then((cache) => cache.addAll(urlsToCache))
        .then(() => self.skipWaiting())
        .catch(err => console.log('Cache install error:', err))
    );
});

// Activation - Clean old caches
self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    if (cacheName !== CACHE_NAME) {
                        return caches.delete(cacheName);
                    }
                })
            );
        }).then(() => self.clients.claim())
    );
});

// Fetch - Network first with cache fallback
self.addEventListener('fetch', (event) => {
    // Skip non-GET requests
    if (event.request.method !== 'GET') return;

    event.respondWith(
        // Try network first
        fetch(event.request)
        .then((response) => {
            // Cache successful responses
            if (response.status === 200) {
                const responseClone = response.clone();
                caches.open(CACHE_NAME).then((cache) => {
                    cache.put(event.request, responseClone);
                });
            }
            return response;
        })
        .catch(() => {
            // Fall back to cache if network fails
            return caches.match(event.request)
                .then((response) => {
                    return response || new Response('Offline - Cache unavailable', {
                        status: 503,
                        statusText: 'Service Unavailable',
                        headers: new Headers({ 'Content-Type': 'text/plain' })
                    });
                });
        })
    );
});

// Background sync for offline actions
self.addEventListener('sync', (event) => {
    if (event.tag === 'sync-user-data') {
        event.waitUntil(
            // Retry failed writes
            fetch('/api/sync', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ pendingOperations: true })
            }).catch(() => console.log('Sync failed, will retry'))
        );
    }
});