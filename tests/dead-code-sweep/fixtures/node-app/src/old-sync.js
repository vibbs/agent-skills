// Sync with the hosted notes service, which was shut down.
const ENDPOINT = 'https://sync.example.invalid/v1/notes';

export async function pushNotes(notes) {
  const response = await fetch(ENDPOINT, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(notes),
  });
  return response.ok;
}

export async function pullNotes() {
  const response = await fetch(ENDPOINT);
  return response.json();
}
