import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)

def get_available_models():
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split('\n')
        models = [line.split()[0] for line in lines[1:]]  # Assuming the first line is a header
        return models
    except subprocess.CalledProcessError as e:
        print(f"Error fetching models: {e.stderr}")
        return []
    except FileNotFoundError:
        print("ollama command not found. Ensure ollama is installed and in your PATH.")
        return []

def run_model(model_name, input_text):
    try:
        result = subprocess.run(['ollama', 'run', model_name], input=input_text, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return f"Error running model: {e.stderr}"
    except FileNotFoundError:
        return "ollama command not found. Ensure ollama is installed and in your PATH."


@app.route('/', methods=['GET', 'POST'])
def index():
    models = get_available_models()
    response = None
    selected_model = request.form.get('model') or (models[0] if models else 'gemma3:1b')
    
    if request.method == 'POST':
        user_input = request.form['user_input']
        response = run_model(selected_model, user_input)

    return render_template_string('''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Abyss</title>
    <style>
        :root {
            --font-family: Arial, sans-serif;
            --primary-color: #00f2c3; /* Example color */
            --secondary-color: #ff6b81; /* Example color */
            --glitch-anim-duration: 1s; /* Example duration */
            --light-grayish-white: #e0e0e0; /* Added for consistency */
        }
        
        body { font-family: var(--font-family); 
            background-color: #f4f4f9; 
            margin: 0; 
            padding: 2rem; 
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
}
        .container { max-width: 600px; margin: auto; background: white; padding: 1.5rem; border-radius: 8px; box-shadow: 0 0 10px 
rgba(0, 0, 0, 0.1); }
        h1 { text-align: center; color: #333; }
        .logo-container { display: flex; justify-content: center; margin-bottom: 2rem; } /* Center the logo */
        img.logo { width:50%; max-width: 80px; height: auto; } /* Ensure the logo scales properly */
        .input-container { position: relative; width: calc(100% - 22px); margin-bottom: 1rem; }
        .holo-input { 
            width: 100%; 
            height: 3.5rem; 
            background: #4c565e; 
            border: none; 
            border-bottom: 2px solid #333; 
            outline: none; 
            padding: 0 1rem; 
            color: var(--light-grayish-white); /* Using the newly defined variable */
            font-family: inherit; 
            font-size: 1.1rem; 
            caret-color: var(--primary-color); 
            z-index: 10; 
            transition: background 0.3s ease, border-color 0.3s ease; 
        }
        .input-label { 
            position: absolute; 
            top: 1rem; 
            left: 1rem; 
            color: var(--light-grayish-white); /* Using the newly defined variable */
            opacity: 0.6; 
            text-transform: uppercase; 
            letter-spacing: 0.1em; 
            pointer-events: none; 
            transition: all 0.3s ease; 
            z-index: 11; 
        }
        .holo-input:focus + .input-label, .holo-input:not(:placeholder-shown) + .input-label { 
            top: -1.5rem; 
            left: 0; 
            font-size: 0.8rem; 
            opacity: 1; 
            color: var(--primary-color); 
        }
        .holo-input:focus + .input-label::before, .holo-input:focus + .input-label::after { 
            content: attr(data-text); 
            position: absolute; 
            top: 0; 
            left: 0; 
            width: 100%; 
            height: 100%; 
            background-color: #212121; 
        }
        .holo-input:focus + .input-label::before { 
            color: var(--secondary-color); 
            animation: glitch-label var(--glitch-anim-duration) cubic-bezier(0.25, 0.46, 0.45, 0.94) both; 
        }
        .holo-input:focus + .input-label::after { 
            color: var(--primary-color); 
            animation: glitch-label var(--glitch-anim-duration) cubic-bezier(0.25, 0.46, 0.45, 0.94) reverse both; 
        }
        .input-border, .input-scanline, .input-glow, .input-corners { position: absolute; top: 0; left: 0; width: 100%; height: 
100%; pointer-events: none; }
        .input-border { border: 1px solid rgba(0, 242, 234, 0.2); opacity: 0.5; transition: all 0.3s ease; }
        .corner { position: absolute; width: 1rem; height: 1rem; border: 2px solid var(--primary-color); transition: all 0.3s 
ease; opacity: 0.5; }
        .corner-tl { top: -0.3rem; left: -0.3rem; border-right: none; border-bottom: none; }
        .corner-tr { top: -0.3rem; right: -0.3rem; border-left: none; border-bottom: none; }
        .corner-bl { bottom: -0.3rem; left: -0.3rem; border-right: none; border-top: none; }
        .corner-br { bottom: -0.3rem; right: -0.3rem; border-left: none; border-top: none; }
        .input-glow { background: radial-gradient(ellipse at center, rgba(0, 242, 234, 0.2) 0%, transparent 70%); opacity: 0; 
transition: opacity 0.5s ease; }
        .holo-input:focus { border-color: transparent; }
        .holo-input:focus ~ .input-border { opacity: 1; border-color: rgba(0, 242, 234, 0.5); }
        .holo-input:focus ~ .input-corners .corner { width: 1.25rem; height: 1.25rem; border-width: 3px; opacity: 1; }
        .holo-input:focus ~ .input-glow { opacity: 1; }
        button { display: block; margin-top: 1rem; margin:1rem auto 0; padding: 0.75rem 1.5rem; background-color: #1f292e; color: 
white; border: none; border-radius: 4px; cursor: pointer; font-size: 1rem; transition: background-color 0.3s ease; }
        button:hover { background-color: #0056b3; }
        select { margin-top: 1rem; padding: 0.75rem 1.5rem; border-radius: 4px; border: 1px solid #ccc; font-size: 1rem; width: 
calc(100% - 2rem); }
    .pre {white-space: pre-wrap;}
    </style>
</head>
<body>
    <div class="container">
       <div class="logo-container">
        <img src="/static/logo.png" alt="Logo" class="logo">
        </div>
        <form method="post">
            
            <select id="model" name="model" class="holo-input">
                {% for model in models %}
                    <option value="{{ model }}" {% if selected_model == model %}selected{% endif %}>{{ model }}</option>
                {% endfor %}
            </select>
            <div class="input-container">
                <label for="user_input" class="input-label" data-text="Input"></label>
                <textarea id="user_input" name="user_input" rows="4" class="holo-input" placeholder="Ask anything"></textarea>
            </div>
            <button type="submit">Submit</button>
        </form>
        {% if response %}
            
            <pre class="pre">{{ response }}</pre>
        {% endif %}
    </div>
</body>
</html>
''', models=models, selected_model=selected_model, response=response)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)