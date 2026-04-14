import urllib.request
import time

time.sleep(5)

try:
    r = urllib.request.urlopen('http://localhost:8005/produto/calc-as-de-moletom-femininas')
    html = r.read().decode('utf-8')
    print('Status: 200, Length:', len(html))

    # Check for rendered variant HTML
    idx = html.find('<div class="variant-section">')
    if idx >= 0:
        print('FOUND variant-section HTML!')
        print(html[idx:idx+500])
    else:
        print('No variant-section HTML in body')
        # Check for the template literal (un-rendered)
        idx2 = html.find('_render_variants')
        if idx2 >= 0:
            print('Found unrendered template at:', html[idx2:idx2+50])
        # Check SKU context
        idx3 = html.find('SKU:')
        if idx3 >= 0:
            print('SKU context:', html[idx3:idx3+300])
except Exception as e:
    print('Error:', e)
