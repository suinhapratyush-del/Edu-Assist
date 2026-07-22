import os
import re
import json
from bs4 import BeautifulSoup

def parse_staff(html_path, txt_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'html.parser')
    
    cards = soup.find_all('div', class_='staff-card')
    
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("# Department Staff\n\n")
        f.write("| Name | Designation | Email | Phone |\n")
        f.write("|---|---|---|---|\n")
        
        for card in cards:
            name_el = card.find(class_='staff-name')
            name = name_el.get_text(strip=True) if name_el else ""
            
            desig_el = card.find(class_='staff-desig')
            desig = desig_el.get_text(strip=True) if desig_el else ""
            
            email_el = card.find('a', href=re.compile(r'^mailto:'))
            email = email_el.get_text(strip=True) if email_el else ""
            
            # Phone usually after fa-phone
            phone = ""
            phone_icon = card.find('i', class_='fa-phone')
            if phone_icon and phone_icon.parent:
                phone = phone_icon.parent.get_text(strip=True)
            
            f.write(f"| {name} | {desig} | {email} | {phone} |\n")

def parse_faculty(html_path, txt_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'html.parser')
    
    # We want to grab head and faculty
    cards = soup.find_all('div', class_='profile-faculty-card')
    
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("# Faculty Members\n\n")
        f.write("| Name | Profile Link | Email | Phone | Area of Interest |\n")
        f.write("|---|---|---|---|---|\n")
        
        for card in cards:
            info = card.find(class_='profile-info')
            if not info: continue
            
            name_a = info.find('h5').find('a') if info.find('h5') else None
            if not name_a: continue
            
            name = name_a.get_text(strip=True)
            link = name_a.get('href', '')
            if link.startswith('/'):
                link = "https://www.iitbhu.ac.in" + link
            
            email_el = info.find('a', href=re.compile(r'^mailto:'))
            email = email_el.get_text(strip=True) if email_el else ""
            
            phone = ""
            phone_icon = info.find('i', class_='fa-phone')
            if phone_icon and phone_icon.parent:
                phone = phone_icon.parent.get_text(strip=True)
            
            area = ""
            area_strong = card.find('strong', string=re.compile('Area of Interest', re.I))
            if area_strong and area_strong.parent:
                area = area_strong.parent.get_text(strip=True).replace("Area of Interest:", "").strip()
            
            f.write(f"| {name} | {link} | {email} | {phone} | {area} |\n")

def parse_specializations(html_path, txt_path):
    with open(html_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the dataModel JS object
    # It looks like: const dataModel = { areas: { "Name": { short: "...", full: "...", faculty: ["..."] }, ... }, faculty: { ... } };
    # We will use some regex to extract the area details because standard JSON parsing will fail due to backticks and trailing commas.
    
    # Simple approach: let's use a regex to find all area names and their faculty.
    # Actually, we can also use BeautifulSoup to parse the initial rendered HTML but the specializations page seems to render via JS.
    
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("# Research Areas & Faculty Expertise\n\n")
        
        # We will parse the JS object string manually
        areas_block = re.search(r'const dataModel = {\s*areas: {(.*?)\},\s*faculty:', content, re.DOTALL)
        if areas_block:
            areas_str = areas_block.group(1)
            # Split by area name: `"Area Name": {`
            area_matches = list(re.finditer(r'"([^"]+)":\s*\{', areas_str))
            
            for i, match in enumerate(area_matches):
                area_name = match.group(1)
                start_idx = match.end()
                end_idx = area_matches[i+1].start() if i+1 < len(area_matches) else len(areas_str)
                
                area_content = areas_str[start_idx:end_idx]
                
                # Extract short description
                short_match = re.search(r'short:\s*"([^"]+)"', area_content)
                desc = short_match.group(1) if short_match else ""
                
                # Extract faculty
                faculty_match = re.search(r'faculty:\s*\[(.*?)\]', area_content)
                faculty_list = []
                if faculty_match:
                    fac_str = faculty_match.group(1)
                    faculty_list = [name.strip(' "\'') for name in fac_str.split(',') if name.strip(' "\'')]
                
                f.write(f"## Field: {area_name.strip()}\n")
                f.write(f"**Description:** {desc}\n\n")
                f.write(f"**Professors:** {', '.join(faculty_list)}\n\n")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    html_dir = os.path.join(base_dir, "data", "htmls")
    txt_dir = os.path.join(base_dir, "data", "txts")
    
    parse_staff(os.path.join(html_dir, "MAT - Staff _ Indian Institute of Technology (BHU) Varanasi.html"),
                os.path.join(txt_dir, "MAT - Staff _ Indian Institute of Technology (BHU) Varanasi.txt"))
                
    parse_faculty(os.path.join(html_dir, "MAT - Faculty _ Indian Institute of Technology (BHU) Varanasi.html"),
                  os.path.join(txt_dir, "MAT - Faculty _ Indian Institute of Technology (BHU) Varanasi.txt"))
                  
    parse_specializations(os.path.join(html_dir, "MAT - Specializations _ Indian Institute of Technology (BHU) Varanasi.html"),
                          os.path.join(txt_dir, "MAT - Specializations _ Indian Institute of Technology (BHU) Varanasi.txt"))
    
    print("Custom parsing completed.")
