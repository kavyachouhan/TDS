# Viva Preparation Guide - Project 2

## Your Design Choices - Key Talking Points

### 1. Why Gemini 2.5 Flash?

**Your Answer:**
"I chose Gemini 2.5 Flash for several strategic reasons:

- **Cost-effectiveness**: Flash models are optimized for high-volume, lower-cost operations, crucial for potentially solving multiple quiz questions in succession
- **Speed**: The 3-minute time limit per quiz requires fast responses. Flash models have lower latency compared to Pro models
- **Sufficient capability**: For data analysis tasks like sums, counts, filtering, and pattern recognition, Flash provides adequate reasoning without the overhead of larger models
- **Google's latest**: The 2.5 Flash represents Google's newest architecture with improved instruction following
- **Project requirement**: The assignment specifically mentioned using Gemini 2.5 Flash"

**Follow-up points:**

- **Temperature: 0.1** - Very low temperature for consistent, deterministic answers (data analysis needs precision, not creativity)
- **Top-p: 0.95** - Nucleus sampling considering top 95% probability mass, reduces randomness
- **Top-k: 40** - Limits consideration to top 40 tokens, further constrains choices
- **Combined effect**: These three parameters together ensure highly deterministic, reproducible answers
- Could have used GPT-4, but Gemini has native JSON mode and better structured output handling

---

### 2. Why Playwright instead of requests/BeautifulSoup?

**Your Answer:**
"The project requirements specifically mention JavaScript-rendered HTML pages. Here's why Playwright was essential:

- **JavaScript execution**: The quiz pages use `document.querySelector("#result").innerHTML = atob(...)` - this is client-side JavaScript that only runs in a browser
- **Base64 decoding**: Quiz content is encoded and decoded at runtime, invisible to static scrapers
- **Dynamic content**: The actual question only appears after JavaScript execution
- **Real browser environment**: Playwright uses actual Chromium, handling all edge cases like timeouts, async loading, etc.
- **Web scraping capability**: Also used for scraping target pages mentioned in quiz questions (demo quiz question 2 requires this)

**I use BeautifulSoup alongside Playwright:**

- Playwright renders the JavaScript
- BeautifulSoup then parses the HTML and converts links to markdown format `[text](url)`
- This preserves link URLs for the LLM to see both text and destination
- Cleans HTML to readable text while maintaining important information

Alternatives considered:

- `requests` + `BeautifulSoup`: Would only see empty `<div id="result"></div>`, not the decoded content
- `Selenium`: Would work, but Playwright is more modern, async-native, and has better Python integration
- `httpx`: Cannot execute JavaScript"

---

### 3. System Architecture - Why this structure?

**Your Answer:**
"I designed the system with separation of concerns:

**Components:**

1. **FastAPI endpoint (`/quiz`)**:

   - Handles HTTP requests/responses
   - Validates secrets (security layer)
   - Returns structured responses

2. **Quiz chain solver**:

   - Orchestrates the flow: fetch → analyze → submit
   - Handles multiple quiz URLs in sequence
   - Implements retry logic for failed attempts

3. **Browser automation**:

   - Isolated page rendering
   - Proper resource cleanup (finally block)
   - Timeout handling

4. **LLM integration**:

   - Single responsibility: question → answer
   - Temperature tuning for consistency
   - Error handling with fallbacks

5. **Answer parsing**:
   - Type detection (number, boolean, JSON, string)
   - Strips markdown artifacts
   - Handles edge cases

**Why async/await throughout:**

- FastAPI is async-native
- Playwright is async-native
- Allows handling multiple requests concurrently
- Better resource utilization during I/O-bound operations (network calls, LLM API calls)"

---

### 4. Error Handling Strategy

**Your Answer:**
"Multi-layered error handling:

1. **HTTP level**:

   - 403 for invalid secrets
   - 400 for malformed JSON (FastAPI automatic)
   - 500 for internal errors with descriptive messages

2. **Browser level**:

   - Timeouts (30s for page load, 5s for #result div)
   - Fallback to full body content if #result missing
   - Proper page cleanup in finally block

3. **LLM level**:

   - Try-catch around generation
   - Fallback answer if LLM fails
   - Retry with error context if answer is wrong

4. **Quiz chain level**:
   - Max attempts limit (10) to prevent infinite loops
   - Continues to next URL even on failures
   - Stores all results for debugging

**Why this matters:**

- 3-minute time constraint requires resilience
- Network issues shouldn't crash the system
- Provides actionable error messages for debugging"

---

### 5. Answer Type Detection - How does it work?

**Your Answer:**
"The `parse_answer()` function implements intelligent type coercion:

````python
1. Strip markdown code blocks (```json, etc.)
2. Try JSON parsing first (most specific)
3. Try numeric parsing (int/float detection)
4. Check for boolean keywords (true/false)
5. Default to string
````

**Why this order?**

- JSON is most structured → try first
- Numbers are unambiguous → try second
- Booleans have keywords → check third
- Strings are catch-all → last resort

**Edge cases handled:**

- LLM adds explanation: 'The answer is 42' → extracts 42
- Markdown formatting: '`json\n{...}\n`' → parses JSON
- Case sensitivity: 'True' vs 'true' → normalized

This is crucial because quiz questions may require different answer types, and LLMs don't always follow format instructions perfectly."

---

### 6. How do you handle quiz chains?

**Your Answer:**
"The quiz chain logic follows the specification:

1. **Submit answer** to current quiz
2. **Check response**:
   - If `correct: true` → get next `url`, continue
   - If `correct: false` → check if next `url` provided
3. **Retry logic**:
   - If wrong but no next URL → refine answer with error context
   - Send previous error to LLM for course correction
   - Re-submit refined answer
4. **Termination**:
   - No more URLs in response → quiz complete
   - Max attempts reached (10) → stop
   - Critical error → stop with error logged

**Why 10 attempts max?**

- Prevents infinite loops if there's a bug
- 3 minutes / 10 = ~18 seconds per quiz (reasonable)
- Balances thoroughness with time constraints"

---

### 7. Security considerations

**Your Answer:**
"Security was important:

1. **Secret validation**: First line of defense, prevents unauthorized access
2. **Environment variables**: Secrets in `.env`, never in code
3. **No secret logging**: Careful not to print secrets in logs
4. **Input validation**: Pydantic models validate incoming requests
5. **`.gitignore`**: Ensures `.env` never committed to repo

**Why this matters:**

- API is public during evaluation period
- Prevents others from using my API quota
- Protects Gemini API key (costs money if abused)
- Follows security best practices"

---

### 8. What would you improve with more time?

**Your Answer:**
"Several enhancements I'd consider:

1. **Data analysis capabilities**:

   - Integrate pandas for actual CSV/JSON parsing
   - Add PDF parsing (PyPDF2/pdfplumber)
   - Image analysis using Gemini's vision capabilities

2. **Caching**:

   - Cache quiz URLs already attempted
   - Avoid re-processing same question

3. **Parallel processing**:

   - If multiple quizzes arrive simultaneously
   - Use background tasks for long-running operations

4. **Better LLM prompting**:

   - Few-shot examples in prompts
   - Chain-of-thought reasoning for complex questions
   - Function calling for structured data extraction

5. **Monitoring**:

   - Add logging framework (loguru)
   - Track success rate, average time
   - Alert on errors

6. **Testing**:
   - Unit tests for each function
   - Mock LLM responses for testing
   - Integration tests for full flow

But given time constraints and requirements, current design is production-ready for the evaluation."

---

### 9. How does the submit URL extraction work?

**Your Answer:**
"I use regex patterns with priority ordering:

1. `POST this JSON to <url>` (demo page format)
2. `Post your answer to <url>` (likely quiz format)
3. `Submit to <url>` (alternative phrasing)
4. Any URL containing 'submit'
5. Last URL in text (fallback)

**Why multiple patterns?**

- Different quiz questions may phrase it differently
- Case-insensitive matching handles variations

### 10. Data File Processing Strategy

**Your Answer:**
"When quiz questions reference CSV, JSON, or PDF files, I automatically:

1. **Download**: Use httpx to fetch the file from URLs found in the question
2. **Parse**: Use pandas for CSV with automatic header detection
3. **Calculate**: Pre-compute exact statistics (sum, mean, min, max, count)
4. **Filter**: If a cutoff value is mentioned in the question, calculate filtered sums (above/below cutoff)
5. **Provide**: Give these exact numerical values to the LLM in the prompt

**Why this matters:**

- **LLMs make arithmetic errors**: Pre-calculating ensures 100% numerical accuracy
- **Edge case handling**: Pandas handles CSV headers, missing values, type conversions automatically
- **Saves tokens**: LLM doesn't need to parse raw data, just use the provided statistics
- **Cutoff detection**: Regex finds cutoff values like 'Cutoff: 5000' and provides filtered statistics

**Example from demo quiz:**

- Question 2 involves a CSV file
- I download it, parse with pandas, calculate sum = 13785
- Provide this exact value to LLM to avoid calculation errors
- LLM just needs to identify that the question asks for the sum

**Code location:** Lines 358-447 in main.py"

---

### 11. Web Scraping Capabilities

**Your Answer:**
"I detect and handle web scraping tasks automatically:

1. **Pattern detection**: Regex finds 'Scrape [url]' or similar patterns in questions
2. **URL extraction**: Parse markdown links `[text](url)` to get the target URL
3. **Render**: Use Playwright to fetch and execute JavaScript on the target page
4. **Extract**: Use regex patterns to find secret codes, specific data, or answers
5. **Integrate**: Add the scraped content to the LLM prompt for analysis

**Why Playwright for scraping too:**

- Target pages may also use JavaScript rendering
- Consistent environment with quiz page rendering
- Handles dynamic content, authentication, cookies if needed
- Timeout handling prevents hanging on slow pages

**Pattern matching for answers:**

- Look for 'secret code: X', 'answer: X', 'code: X'
- Case-insensitive matching
- Multiple pattern attempts for robustness

**Example from demo quiz:**

- Question 2 requires scraping a specific URL to find a secret code
- I render the page, extract the code using regex
- Return it as the answer (13785 in the demo)

**Code location:** Lines 426-447 in main.py"

---

### 12. Deployment considerations

**Your Answer:**
"I provided multiple deployment options: used different wording than expected."

---

### 10. Deployment considerations

**Your Answer:**
"I provided multiple deployment options:

**Railway/Render (recommended):**

- Free tier sufficient for evaluation
- Auto-deploy from GitHub
- Easy environment variable management
- Good uptime

**Dockerfile:**

- Ensures consistent environment
- Installs Playwright browsers properly
- Could deploy to any container platform

**Key deployment challenges:**

1. **Playwright browsers**: Need `playwright install chromium` in build
2. **System dependencies**: Chromium needs specific libs (handled by Playwright)
3. **Port binding**: FastAPI defaults to 8000, but platforms may require dynamic port
4. **Startup time**: Browser initialization adds ~2-3 seconds

**Why not serverless (Vercel/Lambda)?**

- Playwright needs full browser
- Startup time exceeds serverless limits
- Container-based deployment more reliable"

---

## Common Viva Questions

### Q: "Why not use GPT-4 instead?"

**A:** "While GPT-4 is more capable, Gemini 2.5 Flash offers better cost-performance ratio for this use case. The quiz tasks are data analysis focused, not creative writing, so Flash's capabilities are sufficient. Also, the project requirements specifically mentioned Gemini 2.5 Flash."

### Q: "How do you handle rate limiting?"

**A:** "Currently using standard timeout handling. In production, I'd add exponential backoff retry logic and monitor API quotas. For the evaluation period, Gemini's free tier should be sufficient for the expected load."

### Q: "What if the LLM gives wrong answers?"

**A:** "The system has retry logic - if an answer is wrong, I send the error message back to the LLM for refinement. The temperature=0.1 setting also ensures consistent answers. For complex questions, I could implement chain-of-thought prompting or break down the question into steps."

### Q: "How do you test this?"

**A:** "I created `test_api.py` that tests: health check, invalid secret handling, and the demo endpoint. For the actual evaluation, I'd monitor logs in real-time and have tested with the demo URL to verify the full flow works."

### Q: "What's your biggest concern for the evaluation?"

**A:** "Time constraints - 3 minutes per quiz is tight when you factor in network latency, browser rendering, LLM API calls, and potential retries. I've optimized with async operations and reasonable timeouts. Also ensuring the deployment stays up during the evaluation window (3-4 PM IST)."

---

## Technical Deep Dives (If Asked)

### Async vs Sync

- FastAPI + Playwright + httpx are all async-native
- Using sync operations would block the event loop
- Async allows concurrent operations during I/O wait

### Browser Lifecycle

- Initialized once at startup (lifespan context manager)
- New page per request, closed in finally block
- Prevents memory leaks from unclosed pages

### Type Coercion Logic

- JSON first (most specific, prevents '42' becoming 42 when JSON expected)
- Numbers second (clear semantics)
- Booleans third (keyword-based)
- String last (catch-all)

### Error Message Quality

- Include context: what failed, what was expected
- Preserve original error messages for debugging
- Return structured responses (not plain text errors)

---

## Show Confidence

- **Know your code**: Be ready to explain any line
- **Acknowledge tradeoffs**: "I chose X over Y because..."
- **Show learning**: "If I did this again, I'd..."
- **Be honest**: If you don't know something, say so (but explain how you'd find out)

## Demo Readiness

Be prepared to:

1. Show your code structure
2. Explain the flow with a diagram (if asked)
3. Show logs from a test run
4. Discuss the test results with the demo endpoint

Good luck! 🚀
