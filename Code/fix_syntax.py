import glob

for f in glob.glob('*.py'):
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Replace the escaped quotes with actual triple quotes
    content = content.replace('\\"\\"\\"', '"""')
    
    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)
