import os
import re

files = ['index.html', 'about-us.html', 'how-tt-works.html', 'faq.html', 'contact-us.html', 'join-the-revolution.html', 'news.html', 'disclaimer.html', 'privacy-policy.html', 'terms-and-conditions.html']

for f_name in files:
    path = os.path.join('/Users/nakul/Downloads/trusterra', f_name)
    if not os.path.exists(path): continue
    
    with open(path, 'r') as f:
        content = f.read()
        
    content = re.sub(
        r'<a[^>]*href="#"[^>]*>\s*<i[^>]*fa-linkedin-in[^>]*></i>\s*</a>',
        '<a href="https://www.linkedin.com/company/trusterra/" target="_blank" class="social-link" aria-label="LinkedIn"><i class="fa-brands fa-linkedin-in"></i></a>',
        content
    )
    
    with open(path, 'w') as f:
        f.write(content)
print("Done")
