import os
import subprocess
import google.generativeai as genai

# --- CONFIGURATION ---
# Replace with your actual API key
os.environ["GOOGLE_API_KEYAIzaSyCbpQPCGK8zbXvdrDWpGhkzK2W5zzKTgd4Y_HERE"
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

# Use a model robust at coding
model = genai.Generatgemini-3-flash-preview-1.5-flash')

def clean_code(text):
    """Removes markdown formatting to get raw python code."""
    if "```python" in text:
        return text.split("```python")[1].split("```")[0].strip()
    elif "```" in text:
        return text.split("```")[1].strip()
    return text

def run_swe_agent(task, max_retries=3):
    print(f"\n🚀 [START] Processing Task: {task}")
    
    # 1. PLAN & ACT: Initial Generation
    # We ask for the solution AND the test suite in one file.
    prompt = f"""
    You are a Python Coding Agent.
    Task: {task}

    REQUIREMENTS:
    1. Write a Python script that solves this task.
    2. Include a `unittest` class or `assert` statements at the bottom under `if __name__ == '__main__':` to verify the code works.
    3. The code must be self-contained in a single file.
    
    Output ONLY the python code block.
    """
    
    current_code = clean_code(model.generate_content(prompt).text)
    
    # 2. THE LOOP
    for attempt in range(max_retries):
        filename = "generated_task.py"
        
        # Save code to file
        with open(filename, "w", encoding="utf-8") as f:
            f.write(current_code)
            
        print(f"   Draft {attempt+1} saved. Running tests...")

        # 3. OBSERVE: Execute the code
        # capture_output=True grabs what would print to the screen
        result = subprocess.run(
            ["python", filename], 
            capture_output=True, 
            text=True
        )
        
        output = result.stdout + result.stderr
        
        # 4. REFLECT: Check if it passed
        if result.returncode == 0:
            print(f"✅ [SUCCESS] Tests passed on attempt {attempt+1}!")
            print("--- Final Output ---")
            print(result.stdout)
            return
        
        else:
            print(f"❌ [FAIL] Error on attempt {attempt+1}.")
            # 5. RETRY: Send error back to Gemini
            print("   Reflecting and fixing...")
            reflection_prompt = f"""
            I tried running your code for task: "{task}"
            
            It failed with this error:
            {output}
            
            Here is the code you wrote:
            {current_code}
            
            Please fix the code and the tests. Output the FULL corrected Python file.
            """
            current_code = clean_code(model.generate_content(reflection_prompt).text)

    print("💀 [FAILURE] Max retries reached.")

# --- RUNNING THE 5 TASKS ---
if __name__ == "__main__":
    # These are the 5 prompts required by your lab problem statement
    tasks = [
        "1. Write a function `is_palindrome(s)` that returns True if a string is a palindrome, ignoring case/spaces.",
        "2. Write a script that creates a file 'test.txt', writes numbers 1-10 into it, then reads and prints the sum.",
        "3. Implement a Stack class with push, pop, and peek methods.",
        "4. Write a function to solve the quadratic equation ax^2 + bx + c = 0.",
        "5. (Tricky) Write a function that takes a list of integers and returns the second largest number. Handle cases with < 2 numbers."
    ]

    for t in tasks:
        run_swe_agent(t)
        print("\n" + "="*50 + "\n")lash')