import json

def handler(event, context):
    request_context = event.get('requestContext', {})
    domain_name = request_context.get('domainName', '')
    stage = request_context.get('stage', '')
    api_url = f"https://{domain_name}/{stage}/" if domain_name and stage else ''
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>File Upload</title>
    <style>
        body {{ font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }}
        .upload-form {{ border: 2px solid #ddd; padding: 30px; border-radius: 8px; }}
        input[type="file"] {{ margin: 20px 0; }}
        button {{ background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }}
        button:hover {{ background: #0056b3; }}
        .message {{ margin-top: 20px; padding: 10px; border-radius: 4px; }}
        .success {{ background: #d4edda; color: #155724; }}
        .error {{ background: #f8d7da; color: #721c24; }}
    </style>
</head>
<body>
    <div class="upload-form">
        <h2>Upload Image or PDF</h2>
        <input type="file" id="fileInput" accept="image/*,.pdf">
        <br>
        <button onclick="uploadFile()">Upload</button>
        <div id="message"></div>
    </div>

    <script>
        const API_URL = '{api_url}';
        
        async function uploadFile() {{
            const fileInput = document.getElementById('fileInput');
            const messageDiv = document.getElementById('message');
            
            if (!fileInput.files[0]) {{
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Please select a file';
                return;
            }}
            
            const file = fileInput.files[0];
            const reader = new FileReader();
            
            reader.onload = async function(e) {{
                const base64File = e.target.result.split(',')[1];
                
                try {{
                    const response = await fetch(API_URL, {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{
                            file: base64File,
                            fileName: file.name
                        }})
                    }});
                    
                    const text = await response.text();
                    let result;
                    try {{
                        result = JSON.parse(text);
                    }} catch {{
                        result = {{ error: text }};
                    }}
                    
                    if (response.ok) {{
                        messageDiv.className = 'message success';
                        messageDiv.textContent = 'File uploaded successfully!';
                        fileInput.value = '';
                    }} else {{
                        messageDiv.className = 'message error';
                        messageDiv.textContent = 'Upload failed: ' + (result.error || text || 'Unknown error');
                    }}
                }} catch (error) {{
                    messageDiv.className = 'message error';
                    messageDiv.textContent = 'Upload failed: ' + error.message;
                }}
            }};
            
            reader.readAsDataURL(file);
        }}
    </script>
</body>
</html>"""
    
    return {
        'statusCode': 200,
        'headers': {
            'Content-Type': 'text/html'
        },
        'body': html
    }
