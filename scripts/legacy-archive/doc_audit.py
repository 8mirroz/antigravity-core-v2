#!/usr/bin/env python3
"""
Documentation audit script for antigravity-core repo
Scans .md, .rst, .txt files for:
- Broken links (HTTP 404, invalid paths)
- Outdated content (version numbers, dates, deprecated references)
- Missing sections (based on common documentation structure)
"""

import os
import re
import sys
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Dict, Tuple, Set
import yaml

# Configuration
REPO_ROOT = Path(__file__).resolve().parents[2]
DOC_EXTENSIONS = {'.md', '.rst', '.txt'}
IGNORE_DIRS = {'.git', '__pycache__', 'node_modules', '.agent', '.qwen'}

# Common documentation sections that should exist
COMMON_SECTIONS = {
    'readme': ['# ', '## Installation', '## Usage', '## Contributing', '## License'],
    'changelog': ['# Changelog', '## [Unreleased]', '## [', '### Added', '### Changed', '### Fixed'],
    'agent_file': ['# 🌌 AGENTS', '## ', '### '],
    'default': ['# ', '## ', '### ']
}

# Patterns for outdated content
OUTDATED_PATTERNS = [
    (r'v\d+\.\d+\.\d+', 'version_number'),
    (r'202\d\d-\d\d-\d\d', 'date'),
    (r'Version:\s*\d+\.\d+', 'version_header'),
    (r'Last updated:\s*\d{4}-\d{2}-\d{2}', 'last_updated'),
]

# Broken link patterns to check
LINK_PATTERNS = [
    r'\[([^\]]+)\]\((https?://[^\)]+)\)',  # [text](url)
    r'\[([^\]]+)\]\(([^)\s]+)\)',           # [text](path)
    r'<(https?://[^>]+)>',                  # <url>
]

def is_ignored_path(path: Path) -> bool:
    """Check if path should be ignored"""
    return any(part in IGNORE_DIRS for part in path.parts)

def find_doc_files(root: Path) -> List[Path]:
    """Find all documentation files"""
    doc_files = []
    for ext in DOC_EXTENSIONS:
        for file_path in root.rglob(f'*{ext}'):
            if not is_ignored_path(file_path):
                doc_files.append(file_path)
    return doc_files

def extract_links(content: str) -> List[Tuple[str, str, int]]:
    """Extract all links from markdown content with line numbers"""
    links = []
    lines = content.split('\n')
    
    for i, line in enumerate(lines, 1):
        # Find [text](url) patterns
        for match in re.finditer(r'\[([^\]]+)\]\(([^)\s]+)\)', line):
            text, url = match.groups()
            links.append((text, url, i))
        
        # Find <url> patterns
        for match in re.finditer(r'<(https?://[^>]+)>', line):
            url = match.group(1)
            links.append((url, url, i))  # Using url as both text and url for consistency
    
    return links

def check_http_link(url: str) -> Tuple[bool, str]:
    """Check if HTTP link is accessible"""
    if not url.startswith(('http://', 'https://')):
        return True, ""  # Not an HTTP link, skip
    
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        req.add_header('Accept', '*/*')
        response = urllib.request.urlopen(req, timeout=10)
        if response.getcode() == 200:
            return True, ""
        else:
            return False, f"HTTP {response.getcode()}"
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}"
    except urllib.error.URLError as e:
        return False, f"URL Error: {str(e.reason)}"
    except Exception as e:
        return False, f"Error: {str(e)}"

def check_file_link(url: str, base_path: Path) -> Tuple[bool, str]:
    """Check if file link exists"""
    if url.startswith(('http://', 'https://', 'mailto:', 'file://')):
        return True, ""  # Not a relative file link
    
    # Handle anchor links
    if '#' in url:
        url = url.split('#')[0]
    
    if not url:
        return True, ""  # Anchor-only link
    
    # Resolve relative path
    link_path = (base_path / url).resolve()
    try:
        link_path.relative_to(REPO_ROOT.resolve())
    except ValueError:
        return False, "Path outside repository"
    
    if link_path.exists() and link_path.is_file():
        return True, ""
    else:
        return False, f"File not found: {url}"

def check_outdated_content(content: str, file_path: Path) -> List[Dict]:
    """Check for potentially outdated content"""
    issues = []
    lines = content.split('\n')
    
    for i, line in enumerate(lines, 1):
        for pattern, issue_type in OUTDATED_PATTERNS:
            matches = re.findall(pattern, line, re.IGNORECASE)
            if matches:
                # Additional context-specific checks
                if issue_type == 'version_number' and 'v' in line:
                    # Check if it looks like a version badge or header
                    if any(x in line.lower() for x in ['badge', 'shield', 'version:', 'release']):
                        issues.append({
                            'line': i,
                            'type': 'outdated_version',
                            'content': line.strip(),
                            'suggestion': 'Consider using dynamic version badge or updating regularly'
                        })
                elif issue_type == 'date':
                    issues.append({
                        'line': i,
                        'type': 'outdated_date',
                        'content': line.strip(),
                        'suggestion': 'Consider using relative dates or automated date updates'
                    })
                elif issue_type == 'version_header':
                    issues.append({
                        'line': i,
                        'type': 'static_version_header',
                        'content': line.strip(),
                        'suggestion': 'Consider generating version from package.json or pyproject.toml'
                    })
                elif issue_type == 'last_updated':
                    issues.append({
                        'line': i,
                        'type': 'manual_last_updated',
                        'content': line.strip(),
                        'suggestion': 'Consider using git log or automated timestamp'
                    })
    
    return issues

def check_missing_sections(content: str, file_path: Path) -> List[Dict]:
    """Check for missing common sections"""
    issues = []
    filename = file_path.name.lower()
    
    # Determine section type
    if 'readme' in filename:
        section_type = 'readme'
    elif 'changelog' in filename:
        section_type = 'changelog'
    elif 'agents' in filename:
        section_type = 'agent_file'
    else:
        section_type = 'default'
    
    required_sections = COMMON_SECTIONS.get(section_type, COMMON_SECTIONS['default'])
    content_lower = content.lower()
    
    for section in required_sections:
        # For header patterns, check if they exist
        if section.startswith('#'):
            header_level = section.count('#')
            header_text = section[header_level:].strip()
            if header_text and header_text.lower() not in content_lower:
                issues.append({
                    'type': 'missing_section',
                    'section': section,
                    'suggestion': f'Consider adding section: {section}'
                })
    
    return issues

def audit_file(file_path: Path) -> Dict:
    """Audit a single documentation file"""
    try:
        content = file_path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        # Try with different encoding
        try:
            content = file_path.read_text(encoding='latin-1')
        except Exception as e:
            return {
                'file': str(file_path.relative_to(REPO_ROOT)),
                'error': f"Could not read file: {str(e)}",
                'links': [],
                'broken_links': [],
                'outdated_content': [],
                'missing_sections': []
            }
    except Exception as e:
        return {
            'file': str(file_path.relative_to(REPO_ROOT)),
            'error': f"Could not read file: {str(e)}",
            'links': [],
            'broken_links': [],
            'outdated_content': [],
            'missing_sections': []
        }
    
    # Extract and check links
    links = extract_links(content)
    broken_links = []
    
    for text, url, line_num in links:
        is_broken = False
        error_msg = ""
        
        if url.startswith(('http://', 'https://')):
            accessible, error = check_http_link(url)
            if not accessible:
                is_broken = True
                error_msg = error
        else:
            # Relative file link
            accessible, error = check_file_link(url, file_path.parent)
            if not accessible:
                is_broken = True
                error_msg = error
        
        if is_broken:
            broken_links.append({
                'line': line_num,
                'text': text,
                'url': url,
                'error': error_msg
            })
    
    # Check for outdated content
    outdated_content = check_outdated_content(content, file_path)
    
    # Check for missing sections
    missing_sections = check_missing_sections(content, file_path)
    
    return {
        'file': str(file_path.relative_to(REPO_ROOT)),
        'links_checked': len(links),
        'broken_links': broken_links,
        'outdated_content': outdated_content,
        'missing_sections': missing_sections,
        'size_lines': len(content.split('\n'))
    }

def generate_report(results: List[Dict]) -> str:
    """Generate audit report"""
    report = []
    report.append("# Documentation Audit Report")
    report.append(f"Generated for: {REPO_ROOT}")
    report.append(f"Files scanned: {len(results)}")
    report.append("")
    
    # Summary statistics
    total_broken = sum(len(r['broken_links']) for r in results)
    total_outdated = sum(len(r['outdated_content']) for r in results)
    total_missing = sum(len(r['missing_sections']) for r in results)
    
    report.append("## Summary")
    report.append(f"- Total broken links: {total_broken}")
    report.append(f"- Total outdated content items: {total_outdated}")
    report.append(f"- Total missing sections: {total_missing}")
    report.append("")
    
    # Files with issues
    files_with_issues = [r for r in results if r['broken_links'] or r['outdated_content'] or r['missing_sections']]
    
    if files_with_issues:
        report.append("## Files Requiring Attention")
        for result in files_with_issues:
            report.append(f"### {result['file']} ({result['size_lines']} lines)")
            
            if result['broken_links']:
                report.append("#### Broken Links:")
                for link in result['broken_links']:
                    report.append(f"- Line {link['line']}: [{link['text']}]({link['url']}) - {link['error']}")
                report.append("")
            
            if result['outdated_content']:
                report.append("#### Outdated Content:")
                for item in result['outdated_content']:
                    report.append(f"- Line {item['line']}: {item['content']}")
                    report.append(f"  *Suggestion: {item['suggestion']}*")
                report.append("")
            
            if result['missing_sections']:
                report.append("#### Missing Sections:")
                for section in result['missing_sections']:
                    report.append(f"- {section['section']}: {section['suggestion']}")
                report.append("")
            
            report.append("--")
            report.append("")
    else:
        report.append("## All documentation files appear to be in good condition!")
        report.append("")
    
    # Detailed broken links
    if total_broken > 0:
        report.append("## Detailed Broken Links")
        for result in results:
            if result['broken_links']:
                report.append(f"### {result['file']}")
                for link in result['broken_links']:
                    report.append(f"- Line {link['line']}: [{link['text']}]({link['url']}) - {link['error']}")
                report.append("")
    
    return "\n".join(report)

def main():
    print("Scanning for documentation files...")
    doc_files = find_doc_files(REPO_ROOT)
    print(f"Found {len(doc_files)} documentation files to audit")
    
    results = []
    for i, file_path in enumerate(doc_files, 1):
        if i % 50 == 0:
            print(f"Processed {i}/{len(doc_files)} files...")
        
        result = audit_file(file_path)
        results.append(result)
    
    print("Generating report...")
    report = generate_report(results)
    
    # Write report to file
    report_path = REPO_ROOT / "archive" / "reports" / "documentation-audit-report.md"
    report_path.write_text(report, encoding='utf-8')
    print(f"Report written to: {report_path}")
    
    # Print summary to console
    total_broken = sum(len(r['broken_links']) for r in results)
    total_outdated = sum(len(r['outdated_content']) for r in results)
    total_missing = sum(len(r['missing_sections']) for r in results)
    
    print(f"\nAudit Complete:")
    print(f"- Files scanned: {len(doc_files)}")
    print(f"- Broken links found: {total_broken}")
    print(f"- Outdated content: {total_outdated}")
    print(f"- Missing sections: {total_missing}")

if __name__ == "__main__":
    main()
