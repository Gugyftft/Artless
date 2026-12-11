# Artless

Find out if fact-checkers have rated a claim. Live: https://artless.onrender.com

## How it works
Artless searches Google's Fact Check Tools API and shows what fact-checkers published. It never decides true or false by itself.

## Limits
- Most true news is never fact-checked, so it often gets no verdict.
- It matches by words and can make mistakes. Open the links.
- Short forms (like GTA) may not be understood.
- Own test of 20 claims: 9 right, 11 with no verdict, 0 wrong. A small test, not proof.
- The free server sleeps, so the first load can be slow.
- Not actively developed after 15 December 2026.

## Run it yourself
1. Get a Google API key and enable Fact Check Tools API.
2. Copy `.env.example` to `.env` and add your key.
3. `pip install -r requirements.txt`
4. `uvicorn api:app`

## Credits
Fonts: Inter and Luxurious Script (SIL Open Font License).