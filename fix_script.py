import os

def fix_html_file(file_path):
    if not os.path.exists(file_path): return
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Navigation link fixes
    content = content.replace('href="/#sell"', 'href="/"')
    content = content.replace('href="/#steps"', 'href="/how-tt-works"')
    content = content.replace('href="/#faq"', 'href="/faq"')
    
    # Specific fixes for index.html
    if 'index.html' in file_path:
        # YouTube fix
        content = content.replace('playlist=jRFW5eWnvFc&controls=1&modestbranding=1&showinfo=0&rel=0', 'playlist=jRFW5eWnvFc&controls=1&modestbranding=1&showinfo=0&rel=0&mute=1')
        
        # GraphQL models query fix (schema doesn't have modelimage)
        old_try_catch = "        try { res = await gqlRequest(`query GetModel($oem_id:Int!){modelData(oem_id:$oem_id){model_id modelname modelimage}}`, { oem_id: Number(oem.oem_id) }); }\n        catch { res = await gqlRequest(`query GetModel($oem_id:Int!){modelData(oem_id:$oem_id){model_id modelname}}`, { oem_id: Number(oem.oem_id) }); }"
        new_query = "        res = await gqlRequest(`query GetModel($oem_id:Int!){modelData(oem_id:$oem_id){model_id modelname}}`, { oem_id: Number(oem.oem_id) });"
        
        content = content.replace(old_try_catch, new_query)
        
    with open(file_path, 'w') as f:
        f.write(content)

files = ['index.html', 'about-us.html', 'how-tt-works.html', 'faq.html', 'contact-us.html', 'join-the-revolution.html', 'news.html', 'disclaimer.html', 'privacy-policy.html', 'terms-and-conditions.html']

for f in files:
    fix_html_file(os.path.join('/Users/nakul/Downloads/trusterra', f))

print("Done")
