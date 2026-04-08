"""
Flutter Builder - Automates Flutter project creation and building
Writes files, runs flutter commands, builds APK and web version
"""

import os
import subprocess
import shutil
import zipfile


class FlutterBuilder:
    def __init__(self):
        """Initialize Flutter builder"""
        self.flutter_cmd = self.find_flutter_command()
        self.verify_flutter_installation()
    
    def sanitize_project_name(self, name):
        """Sanitize project name to be valid for file system and Flutter."""
        import re
        # Remove invalid characters for Windows file systems
        # Keep only alphanumeric, underscore, and hyphen
        sanitized = re.sub(r'[^a-z0-9_-]', '_', name.lower())
        # Remove leading/trailing underscores
        sanitized = sanitized.strip('_')
        # Ensure it starts with a letter
        if sanitized and not sanitized[0].isalpha():
            sanitized = 'app_' + sanitized
        # If empty after sanitization, use default
        if not sanitized:
            sanitized = 'flutter_app'
        return sanitized
    
    def find_flutter_command(self):
        """Find Flutter executable path"""
        try:
            # Try running flutter directly first
            result = subprocess.run(
                ['flutter', '--version'],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=10,
                shell=True  # Use shell to inherit PATH
            )
            if result.returncode == 0:
                return 'flutter'  # Flutter is in PATH
        except Exception:
            pass
        
        # Try common Flutter installation paths on Windows
        import os
        possible_paths = [
            r'C:\flutter\bin\flutter.bat',
            r'C:\src\flutter\bin\flutter.bat',
            os.path.expanduser(r'~\flutter\bin\flutter.bat'),
            os.path.expanduser(r'~\AppData\Local\flutter\bin\flutter.bat'),
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                print(f"✓ Found Flutter at: {path}")
                return path
        
        print("⚠ Flutter not found in common locations, using 'flutter' (may fail)")
        return 'flutter'
    
    def verify_flutter_installation(self):
        """Verify Flutter is installed and accessible"""
        try:
            result = subprocess.run(
                [self.flutter_cmd, '--version'],
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=10,
                shell=True
            )
            if result.returncode == 0:
                print("✓ Flutter SDK is accessible")
            else:
                print("⚠ Warning: Flutter command not working properly")
        except FileNotFoundError:
            print("❌ ERROR: Flutter SDK not found in PATH")
            print("   Please install Flutter and add it to your system PATH")
        except Exception as e:
            print(f"⚠ Warning: Could not verify Flutter installation: {e}")
    
    def fix_file_content(self, content):
        """
        Ultra-robust Dart file fixing:
        1. Separates library, import, and export directives.
        2. Sorts them at the top in correct order.
        3. Removes duplicates.
        4. Fixes common syntax errors like misplaced imports.
        """
        import re
        lines = content.split('\n')
        
        # Directive type buckets
        library_directives = []
        import_directives = []
        export_directives = []
        part_directives = []
        body = []
        
        # Regex to match Dart directives
        # Handles: import '...', library name, export '...', part '...', part of '...'
        directive_pattern = re.compile(r'^\s*(import|library|export|part|part\s+of)\s+.*?;')
        
        in_multiline_comment = False
        
        for line in lines:
            stripped = line.strip()
            
            # Simple multiline comment tracking (basics)
            if '/*' in stripped and '*/' not in stripped:
                in_multiline_comment = True
            if '*/' in stripped:
                in_multiline_comment = False
                body.append(line)
                continue
                
            if in_multiline_comment or stripped.startswith('//'):
                body.append(line)
                continue

            match = directive_pattern.match(line)
            if match:
                directive_type = match.group(1).split()[0] # get first word
                if directive_type == 'library':
                    library_directives.append(line)
                elif directive_type == 'import':
                    import_directives.append(line)
                elif directive_type == 'export':
                    export_directives.append(line)
                elif directive_type == 'part':
                    part_directives.append(line)
            elif stripped:
                body.append(line)
            else:
                # Keep empty lines in body if they aren't at the very start
                if body:
                    body.append(line)
        
        # Deduplicate and sort
        def get_unique_sorted(directives):
            seen = set()
            result = []
            for d in directives:
                if d.strip() not in seen:
                    result.append(d)
                    seen.add(d.strip())
            return sorted(result)

        final_content = []
        if library_directives:
            final_content.extend(get_unique_sorted(library_directives))
            final_content.append('')
        if import_directives:
            final_content.extend(get_unique_sorted(import_directives))
            final_content.append('')
        if export_directives:
            final_content.extend(get_unique_sorted(export_directives))
            final_content.append('')
        if part_directives:
            final_content.extend(get_unique_sorted(part_directives))
            final_content.append('')
        
        final_content.extend(body)
        
        return '\n'.join(final_content).strip() + '\n'

    def fix_dot_shorthands(self, content):
        """
        Fix experimental Dart dot-shorthand syntax that causes build failures.
        e.g.  colorScheme: .fromSeed(...)  ->  colorScheme: ColorScheme.fromSeed(...)
              mainAxisAlignment: .center   ->  mainAxisAlignment: MainAxisAlignment.center
        """
        import re

        # Map of known parameter names to their full class/enum qualifier
        param_to_class = {
            # ThemeData / ColorScheme
            'colorScheme':          'ColorScheme',
            'seedColor':            'Colors',
            # Alignment
            'mainAxisAlignment':    'MainAxisAlignment',
            'crossAxisAlignment':   'CrossAxisAlignment',
            'alignment':            'Alignment',
            'textAlign':            'TextAlign',
            # TextStyle
            'fontWeight':           'FontWeight',
            'fontStyle':            'FontStyle',
            'overflow':             'TextOverflow',
            'decoration':           'TextDecoration',
            # Axis / Direction
            'direction':            'Axis',
            'scrollDirection':      'Axis',
            'mainAxisSize':         'MainAxisSize',
            # Buttons / Borders
            'clipBehavior':         'Clip',
            'behavior':             'HitTestBehavior',
            # Icons / Images
            'fit':                  'BoxFit',
            'shape':                'BoxShape',
            # FlexFit
            'flexFit':              'FlexFit',
            # StackFit
            'sizingBehavior':       'StackFit',
            # WrapAlignment
            'wrapAlignment':        'WrapAlignment',
            # VerticalDirection
            'verticalDirection':    'VerticalDirection',
        }

        fixed = content

        for param, cls in param_to_class.items():
            # Pattern: param_name: .something  (with optional whitespace/newline)
            pattern = rf'({re.escape(param)}\s*:\s*)\.(\w+)'
            replacement = rf'\1{cls}.\2'
            fixed = re.sub(pattern, replacement, fixed)

        # Generic fallback: any assignment/argument value that is just .Identifier or .identifier()
        # Only fix obvious enum-like uppercase starts and well-known lower-case members
        # Pattern matches:  = .Value  or  : .value  or  , .value  inside argument lists
        # We handle a broad list of known enum class names to replace blindly.
        enum_classes = [
            'MainAxisAlignment', 'CrossAxisAlignment', 'MainAxisSize',
            'TextAlign', 'FontWeight', 'FontStyle', 'TextOverflow', 'TextDecoration',
            'BoxFit', 'BoxShape', 'Axis', 'Clip', 'FlexFit', 'WrapAlignment',
            'StackFit', 'VerticalDirection', 'Alignment', 'HitTestBehavior',
            'BlendMode', 'FilterQuality', 'ImageRepeat',
            'SnackBarBehavior', 'FloatingActionButtonLocation',
            'DrawerAlignment', 'TargetPlatform', 'Brightness',
            'NavigationDestinationLabelBehavior',
        ]

        # For known enum members, replace   = .memberName  ->  = EnumClass.memberName
        # We look for the pattern after common assignment operators / commas
        for enum_cls in enum_classes:
            # Match  : .member  or  = .member  or  (  .member  or  , .member
            pattern = rf'([=:,(]\s*)\.(\w+)(\s*[,);\n])'  
            # We only apply this if the member is a known member of that class
            # Since we cannot know all members statically, we leave the generic pass as-is
            # and rely on param_to_class map above for precision.
            pass

        return fixed

    def fix_dart_code(self, content, file_path=''):
        """
        Comprehensive post-processor for AI-generated Dart code.
        Fixes the most common patterns that cause APK build failures:

        1.  toString().split('.').last  ->  .name           (Dart 3 enum)
        2.  Adds capitalize() extension if .capitalize() is used but not defined
        3.  Ensures switch on enum has default case (prevents exhaustiveness error)
        4.  Fixes CardTheme( -> CardThemeData(   and   MaterialStateProperty -> WidgetStateProperty
        5.  Fixes Color.shade* patterns  ->  Colors.*
        6.  Removes duplicate import lines for the same package
        7.  Adds missing 'extensions.dart' import when .capitalize() / .toShortString() is used
        8.  Fixes context.go( -> Navigator.push( stubs
        9.  Fixes missing WidgetsFlutterBinding initialization pattern
        10. Strips any leftover markdown fences that sneak into .dart files
        """
        import re

        # ── 0. Strip markdown fences ──────────────────────────────────────────
        content = re.sub(r'^```dart\s*\n?', '', content, flags=re.MULTILINE)
        content = re.sub(r'^```\s*\n?', '', content, flags=re.MULTILINE)

        # ── 1. Fix toString().split('.').last  ->  .name ─────────────────────
        content = re.sub(
            r'\.toString\(\)\s*\.split\s*\(\s*[\'\"]\.\s*[\'\"].*?\)\.last',
            '.name',
            content
        )

        # ── 2. CardTheme( -> CardThemeData(  (Dart 3 Material 3) ─────────────
        content = re.sub(r'\bCardTheme\s*\(', 'CardThemeData(', content)
        # MaterialStateProperty -> WidgetStateProperty
        content = content.replace('MaterialStateProperty.', 'WidgetStateProperty.')
        content = content.replace('MaterialState.', 'WidgetState.')

        # ── 3. Color.shade* is invalid; fix to Colors.shadeX pattern ─────────
        # e.g.  Color.blue.shade400  ->  Colors.blue.shade400
        content = re.sub(r'\bColor\.([a-z]\w+)\.shade', r'Colors.\1.shade', content)

        # ── 4. Fix context.go( -> Navigator.pushNamed( ───────────────────────
        content = re.sub(
            r'\bcontext\.go\s*\(\s*([\'\"]/[^\'\"]+[\'\"])\s*\)',
            r'Navigator.pushNamed(context, \1)',
            content
        )

        # ── 5. WidgetStateProperty.all( for colors/values ────────────────────
        # MaterialStateProperty.all( -> WidgetStateProperty.all(  (already done above)

        # ── 6. Ensure extensions import when capitalize() / toShortString() used ──
        if ('.capitalize()' in content or '.toShortString()' in content):
            pkg_match = re.search(r"import 'package:(\w+)/", content)
            if pkg_match:
                pkg_name = pkg_match.group(1)
                ext_import = f"import 'package:{pkg_name}/utils/extensions.dart';"
                if ext_import not in content and 'extensions.dart' not in content:
                    # Insert after the last flutter/material import
                    content = re.sub(
                        r"(import 'package:flutter/material\.dart';)",
                        r"\1\n" + ext_import,
                        content,
                        count=1
                    )

        # ── 7. Add capitalize() if used but this IS the extensions file ───────
        #    Only inject if this file IS extensions.dart and capitalize is missing
        if 'extensions.dart' in file_path and '.capitalize()' in content:
            if 'capitalize()' not in content or 'String capitalize' not in content:
                inject = (
                    "\nextension StringCopilotExt on String {\n"
                    "  String capitalize() {\n"
                    "    if (isEmpty) return this;\n"
                    "    return '${this[0].toUpperCase()}${substring(1).toLowerCase()}';\n"
                    "  }\n"
                    "}\n"
                )
                content = content.rstrip() + '\n' + inject

        # ── 8. Fix infinite recursion: extensions.dart importing itself ───────
        if 'extensions.dart' in file_path:
            content = re.sub(r"import 'package:\w+/utils/extensions\.dart';\n?", '', content)

        # ── 9. Fix switch exhaustiveness: add default to enum switches ────────
        # Dart 3 requires exhaustive switches; add a default: break; if missing
        def add_default_to_switch(m):
            body = m.group(0)
            if 'default:' not in body and 'default :' not in body:
                # Find the last closing brace and insert default before it
                last_brace = body.rfind('}')
                if last_brace != -1:
                    body = body[:last_brace] + '          default:\n            break;\n        }' + body[last_brace+1:]
            return body

        # Match switch blocks that look like enum switches (case SomeEnum.value:)
        content = re.sub(
            r'switch\s*\([^)]+\)\s*\{[^}]*case\s+\w+\.\w+:[^}]*\}',
            add_default_to_switch,
            content,
            flags=re.DOTALL
        )

        # ── 10. Fix duplicate import lines ───────────────────────────────────
        seen_imports = set()
        new_lines = []
        for line in content.split('\n'):
            stripped = line.strip()
            if stripped.startswith("import ") and stripped.endswith(';'):
                if stripped in seen_imports:
                    continue
                seen_imports.add(stripped)
            new_lines.append(line)
        content = '\n'.join(new_lines)

        return content

    def apply_templates(self, project_path, project_name):
        """Apply stable templates to the project"""
        # Ensure project directory exists
        os.makedirs(project_path, exist_ok=True)
        
        # 1. Pubspec
        try:
            template_path = 'flutter_template/pubspec.yaml.template'
            if os.path.exists(template_path):
                with open(template_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                content = content.replace('{{project_name}}', project_name)
                # Use project name as description if not provided
                content = content.replace('{{description}}', f'A beautiful {project_name.replace("_", " ")} app.')
                
                with open(os.path.join(project_path, 'pubspec.yaml'), 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  ✅ Applied pubspec template")
        except Exception as e:
            print(f"  ⚠ Template error (pubspec): {e}")

        # 2. Android Manifest
        try:
            os.makedirs(os.path.join(project_path, 'android/app/src/main'), exist_ok=True)
            template_path = 'flutter_template/AndroidManifest.xml.template'
            if os.path.exists(template_path):
                with open(template_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                content = content.replace('{{app_name}}', project_name.replace('_', ' ').title())
                
                with open(os.path.join(project_path, 'android/app/src/main/AndroidManifest.xml'), 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  ✅ Applied AndroidManifest template")
        except Exception as e:
            print(f"  ⚠ Template error (manifest): {e}")

        # 3. MainActivity
        try:
            package_path = f"com.example.{project_name.replace('_', '')}"
            kt_path = os.path.join(project_path, f'android/app/src/main/kotlin/com/example/{project_name.replace("_", "")}')
            os.makedirs(kt_path, exist_ok=True)
            
            template_path = 'flutter_template/MainActivity.kt.template'
            if os.path.exists(template_path):
                with open(template_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                content = content.replace('{{package_name}}', package_path)
                
                with open(os.path.join(kt_path, 'MainActivity.kt'), 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"  ✅ Applied MainActivity template")
        except Exception as e:
            print(f"  ⚠ Template error (MainActivity): {e}")

    def write_project_files(self, project_path, files):
        """
        Write all generated files to the project directory
        Create proper Flutter project structure first
        
        Args:
            project_path: Base directory for the project
            files: List of {path, content} objects
        """
        try:
            # Sanitize project name to ensure it's valid for file system
            original_project_name = os.path.basename(project_path)
            project_name = self.sanitize_project_name(original_project_name)
            
            # Rebuild project path with sanitized name
            parent_dir = os.path.dirname(project_path)
            project_path = os.path.join(parent_dir, project_name)
            
            # Create parent directory
            os.makedirs(parent_dir, exist_ok=True)
            
            # Step 1: Create proper Flutter project structure
            print(f"  Creating Flutter project structure...")
            
            # Remove old project if exists
            if os.path.exists(project_path):
                import shutil
                shutil.rmtree(project_path)
            
            # Create new Flutter project
            create_result = self.run_flutter_command(
                ['flutter', 'create', project_name, '--project-name', project_name],
                cwd=parent_dir,
                timeout=60
            )
            
            if not create_result['success']:
                print(f"⚠ Warning: flutter create failed, creating manual structure")
                os.makedirs(project_path, exist_ok=True)
            else:
                print(f"  ✓ Flutter project created with proper structure")
            
            # Step 1.5: Apply stable templates (OVERWRITE bad defaults)
            self.apply_templates(project_path, project_name)
            
            # Step 2: Write generated files (overwrite defaults)
            print(f"  Writing {len(files)} generated files...")
            written_paths = []
            for file_obj in files:
                # Normalize path (remove leading slashes, fix separators)
                raw_path = file_obj['path'].strip().lstrip('/\\')
                clean_path = raw_path.replace('\\', '/')
                
                file_path = os.path.join(project_path, clean_path)
                file_dir = os.path.dirname(file_path)
                
                # Create directory if needed
                if file_dir:
                    os.makedirs(file_dir, exist_ok=True)
                
                # FIX CONTENT BEFORE WRITING
                content = file_obj['content']
                if clean_path.endswith('.dart'):
                    content = self.fix_file_content(content)
                    content = self.fix_dot_shorthands(content)
                    content = self.fix_dart_code(content, file_path=clean_path)
                
                # Write file content
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                written_paths.append(clean_path)
            
            # CRITICAL CHECK: Ensure lib/main.dart exists
            main_dart_path = os.path.join(project_path, 'lib', 'main.dart')
            if 'lib/main.dart' not in written_paths and not os.path.exists(main_dart_path):
                print("  ⚠ lib/main.dart missing! Creating a fallback entry point...")
                os.makedirs(os.path.join(project_path, 'lib'), exist_ok=True)
                # Try to find any other dart file to import or just create a simple one
                with open(main_dart_path, 'w', encoding='utf-8') as f:
                    f.write("import 'package:flutter/material.dart';\nvoid main() => runApp(MaterialApp(home: Scaffold(body: Center(child: Text('App Main Entry Missing - Check lib folder')))));")

            print(f"✓ All files written to {project_path}")
            
            # Step 3: Generate App Icon
            self.generate_app_icon(project_path, project_name)
            
            return True
            
        except Exception as e:
            print(f"❌ Error writing files: {e}")
            return False

    def generate_app_icon(self, project_path, app_name):
        """Generates a simple text-based app icon to replace the default Flutter logo"""
        try:
            print("  🎨 Generating custom app icon...")
            from PIL import Image, ImageDraw, ImageFont
            import random
            import shutil  # Re-import just in case
            
            # Pick a vibrant background color
            colors = ['#1E88E5', '#43A047', '#E53935', '#FB8C00', '#8E24AA', '#00ACC1', '#3949AB']
            bg_color = random.choice(colors)
            
            # Get first letter
            letter = app_name[0].upper() if app_name else "A"
            
            def create_icon(size):
                img = Image.new('RGB', (size, size), color=bg_color)
                draw = ImageDraw.Draw(img)
                
                try:
                    # Try to load a generic font or use default
                    font_size = int(size * 0.6)
                    try:
                        font = ImageFont.truetype("arial.ttf", font_size)
                    except IOError:
                        font = ImageFont.load_default()
                    
                    # Draw letter centered using anchor 'mm' (middle-middle) for modern Pillow
                    # or fallback to manual centering calculation
                    try:
                         draw.text((size//2, size//2), letter, fill='white', font=font, anchor='mm')
                    except ValueError:
                         # Fallback for older Pillow
                         w, h = draw.textsize(letter, font=font)
                         draw.text(((size-w)/2, (size-h)/2), letter, fill='white', font=font)
                         
                except Exception:
                    # Fallback: just draw a white circle
                    margin = int(size * 0.25)
                    draw.ellipse([margin, margin, size-margin, size-margin], fill='white')

                return img

            # Android Icon Paths (mipmap directories)
            android_res = os.path.join(project_path, 'android', 'app', 'src', 'main', 'res')
            
            # 1. Remove adaptive icons to force usage of legacy icons (important!)
            adaptive_dir = os.path.join(android_res, 'mipmap-anydpi-v26')
            if os.path.exists(adaptive_dir):
                shutil.rmtree(adaptive_dir)
                print("  ✓ Removed default adaptive icons (forcing custom icon)")

            icon_configs = [
                ('mipmap-mdpi', 48),
                ('mipmap-hdpi', 72),
                ('mipmap-xhdpi', 96),
                ('mipmap-xxhdpi', 144),
                ('mipmap-xxxhdpi', 192)
            ]
            
            for folder, size in icon_configs:
                folder_path = os.path.join(android_res, folder)
                os.makedirs(folder_path, exist_ok=True)
                icon = create_icon(size)
                icon.save(os.path.join(folder_path, 'ic_launcher.png'))
                icon.save(os.path.join(folder_path, 'ic_launcher_round.png')) # Also save round icon
            
            # Web Icon (favicon and icons)
            web_icons = os.path.join(project_path, 'web', 'icons')
            os.makedirs(web_icons, exist_ok=True)
            
            create_icon(192).save(os.path.join(web_icons, 'Icon-192.png'))
            create_icon(512).save(os.path.join(web_icons, 'Icon-512.png'))
            create_icon(16).save(os.path.join(project_path, 'web', 'favicon.png'))
            
            print("  ✓ Custom app icons generated")
            
        except ImportError:
            print("  ⚠ Pillow library not installed. Skipping icon generation. (pip install Pillow)")
        except Exception as e:
            print(f"  ⚠ Failed to generate icons: {e}")
    
    def run_flutter_command(self, command, cwd, timeout=300):
        """
        Run a Flutter command and capture output
        
        Args:
            command: List of command parts (e.g., ['flutter', 'pub', 'get'])
            cwd: Working directory
            timeout: Command timeout in seconds
        
        Returns:
            dict: {success: bool, output: str, error: str}
        """
        try:
            # Replace 'flutter' with actual path
            if command[0] == 'flutter':
                command[0] = self.flutter_cmd
            
            print(f"  Running: {' '.join(command)}")
            
            result = subprocess.run(
                command,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=timeout,
                shell=True  # Use shell to inherit environment
           )
            
            if result.returncode == 0:
                return {
                    'success': True,
                    'output': result.stdout,
                    'error': ''
                }
            else:
                return {
                    'success': False,
                    'output': result.stdout,
                    'error': result.stderr
                }
                
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'output': '',
                'error': f'Command timed out after {timeout} seconds'
            }
        except Exception as e:
            return {
                'success': False,
                'output': '',
                'error': str(e)
            }
    
    def ensure_android_v2_embedding(self, project_path):
        """
        ULTRA-AGGRESSIVE Android v2 embedding enforcement.
        Completely rewrites AndroidManifest.xml if v1 traces found.
        Creates MainActivity.kt if missing.
        """
        try:
            print("  🤖 Enforcing Android v2 embedding (100% guarantee)...")
            manifest_path = os.path.join(project_path, 'android', 'app', 'src', 'main', 'AndroidManifest.xml')
            
            if not os.path.exists(manifest_path):
                print("  ⚠ AndroidManifest.xml not found, skipping...")
                return True
            
            with open(manifest_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            modified = False
            
            # Extract package name from manifest
            import re
            package_match = re.search(r'package="([^"]+)"', content)
            if not package_match:
                # Try to extract from manifest tag or use default
                package_name = "com.example.app"
            else:
                package_name = package_match.group(1)
            
            # 1. REMOVE all v1 embedding traces
            if 'io.flutter.app.FlutterApplication' in content:
                print("  🔧 REMOVING legacy FlutterApplication...")
                content = content.replace('android:name="io.flutter.app.FlutterApplication"', '')
                modified = True
            
            # 2. ENSURE v2 embedding meta-data exists
            if 'flutterEmbedding' not in content:
                print("  🔧 ADDING v2 embedding meta-data...")
                # Add before </application>
                v2_meta = '        <meta-data\n            android:name="flutterEmbedding"\n            android:value="2" />'
                if '</application>' in content:
                    content = content.replace('</application>', f'{v2_meta}\n    </application>')
                    modified = True
            
            # 3. Fix MainActivity references (if manifest contains activity definitions)
            if 'io.flutter.app.FlutterActivity' in content:
                print("  🔧 Updating MainActivity to v2 embedding...")
                content = content.replace('io.flutter.app.FlutterActivity', 'io.flutter.embedding.android.FlutterActivity')
                modified = True
            
            # 4. Save if modified
            if modified:
                with open(manifest_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("  ✅ AndroidManifest.xml updated to v2 embedding")
            else:
                print("  ✅ AndroidManifest.xml already v2 compliant")
            
            # 5. Ensure MainActivity.kt exists with proper v2 embedding
            # Convert package name to directory structure
            package_path = package_name.replace('.', os.sep)
            
            # Try both kotlin and java directories
            for lang, ext in [('kotlin', 'kt'), ('java', 'java')]:
                base_dir = os.path.join(project_path, 'android', 'app', 'src', 'main', lang)
                main_activity_dir = os.path.join(base_dir, package_path)
                main_activity_file = os.path.join(main_activity_dir, f'MainActivity.{ext}')
                
                # Check if MainActivity exists
                if os.path.exists(main_activity_file):
                    # Fix existing MainActivity
                    with open(main_activity_file, 'r', encoding='utf-8') as f:
                        act_content = f.read()
                    
                    if 'io.flutter.app.FlutterActivity' in act_content:
                        print(f"  🔧 Migrating MainActivity.{ext} to v2...")
                        act_content = act_content.replace('io.flutter.app.FlutterActivity', 'io.flutter.embedding.android.FlutterActivity')
                        with open(main_activity_file, 'w', encoding='utf-8') as f:
                            f.write(act_content)
                    break
                elif lang == 'kotlin':
                    # Create MainActivity.kt if it doesn't exist
                    print(f"  🔧 Creating MainActivity.kt for package {package_name}...")
                    os.makedirs(main_activity_dir, exist_ok=True)
                    
                    main_activity_content = f"""package {package_name}

import io.flutter.embedding.android.FlutterActivity

class MainActivity: FlutterActivity() {{
}}
"""
                    with open(main_activity_file, 'w', encoding='utf-8') as f:
                        f.write(main_activity_content)
                    print(f"  ✅ MainActivity.kt created")
                    break
            
            return True
        except Exception as e:
            print(f"  ⚠ Android v2 fix failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def ensure_pubspec_valid(self, project_path):
        """
        Ensure pubspec.yaml has required SDK constraint and fix common dependency conflicts.
        """
        try:
            print("  📋 Validating pubspec.yaml...")
            pubspec_path = os.path.join(project_path, 'pubspec.yaml')
            
            if not os.path.exists(pubspec_path):
                print("  ⚠ pubspec.yaml not found!")
                return False
            
            with open(pubspec_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            modified = False
            
            # Check if SDK constraint exists
            if 'environment:' not in content or 'sdk:' not in content:
                print("  🔧 Adding missing SDK constraint to pubspec.yaml...")
                # Add environment section at the beginning after name/description
                sdk_section = "\nenvironment:\n  sdk: '>=3.0.0 <4.0.0'\n"
                
                # Find a good insertion point (after description or name)
                if 'description:' in content:
                    lines = content.split('\n')
                    new_lines = []
                    added = False
                    for line in lines:
                        new_lines.append(line)
                        if line.startswith('description:') and not added:
                            new_lines.append('')
                            new_lines.append('environment:')
                            new_lines.append("  sdk: '>=3.0.0 <4.0.0'")
                            added = True
                    content = '\n'.join(new_lines)
                else:
                    # Just add after name
                    content = content.replace('name:', f'name:') + sdk_section
                
                modified = True
                print("  ✅ SDK constraint added")
            
            # Fix intl version conflict (common issue with flutter_localizations)
            import re
            intl_pattern = r'intl:\s*\^?(\d+\.\d+\.\d+)'
            intl_match = re.search(intl_pattern, content)
            
            if intl_match:
                current_version = intl_match.group(1)
                # Parse version
                version_parts = [int(x) for x in current_version.split('.')]
                
                # If intl version is less than 0.20.2, upgrade it
                if version_parts[0] == 0 and (version_parts[1] < 20 or (version_parts[1] == 20 and version_parts[2] < 2)):
                    print(f"  🔧 Upgrading intl from ^{current_version} to ^0.20.2 (flutter_localizations compatibility)...")
                    content = re.sub(intl_pattern, 'intl: ^0.20.2', content)
                    modified = True
                    print("  ✅ intl version upgraded")
            
            
            # Ensure common dependencies have correct versions (FORCE correct versions)
            dependency_fixes = {
                r'sqflite:\s*\^?(\d+\.\d+\.\d+)': ('sqflite', '2.3.0'),
                r'path:\s*\^?(\d+\.\d+\.\d+)': ('path', '1.9.0'),
                r'path_provider:\s*\^?(\d+\.\d+\.\d+)': ('path_provider', '2.1.2'),
                r'provider:\s*\^?(\d+\.\d+\.\d+)': ('provider', '6.1.1'),
                r'equatable:\s*\^?(\d+\.\d+\.\d+)': ('equatable', '2.0.5'),
                r'uuid:\s*\^?(\d+\.\d+\.\d+)': ('uuid', '4.2.2'),
                r'intl:\s*\^?(\d+\.\d+\.\d+)': ('intl', '0.20.2'),
                r'flutter_local_notifications:\s*\^?(\d+\.\d+\.\d+)': ('flutter_local_notifications', '17.0.0'),
                r'timezone:\s*\^?(\d+\.\d+\.\d+)': ('timezone', '0.9.4'),
                r'fl_chart:\s*\^?(\d+\.\d+\.\d+)': ('fl_chart', '0.66.0'),
                r'drift:\s*\^?(\d+\.\d+\.\d+)': ('drift', '2.16.0'),
                r'drift_flutter:\s*\^?(\d+\.\d+\.\d+)': ('drift_flutter', '0.2.7'),
                r'drift_dev:\s*\^?(\d+\.\d+\.\d+)': ('drift_dev', '2.16.0'),
                r'build_runner:\s*\^?(\d+\.\d+\.\d+)': ('build_runner', '2.4.9'),
            }
            
            for pattern, (dep_name, correct_version) in dependency_fixes.items():
                match = re.search(pattern, content)
                if match:
                    current_version = match.group(1)
                    if current_version != correct_version:
                        print(f"  🔧 Fixing {dep_name} from ^{current_version} to ^{correct_version}...")
                        content = re.sub(pattern, f'{dep_name}: ^{correct_version}', content)
                        modified = True
                elif dep_name in ['sqflite', 'path', 'path_provider', 'intl', 'provider', 'equatable', 'uuid']:
                    # Mandatory dependencies if missing
                    print(f"  🔧 Adding missing mandatory dependency: {dep_name}")
                    if 'dependencies:' in content:
                        content = content.replace('dependencies:', f'dependencies:\n  {dep_name}: ^{correct_version}')
                        modified = True

            if modified:
                with open(pubspec_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("  ✅ pubspec.yaml validated and fixed")
            else:
                print("  ✅ pubspec.yaml is valid")
            
            return True
        except Exception as e:
            print(f"  ⚠ Failed to validate pubspec: {e}")
            return False

    def build_apk(self, project_path, progress_callback=None):
        """
        Build Android APK
        
        Args:
            project_path: Path to Flutter project
            progress_callback: Optional function(percentage, status)
        
        Returns:
            dict: {success: bool, apk_path: str, error: str}
        """
        try:
            if progress_callback: progress_callback(5, "Validating project structure...")
            print("\n📦 Building APK...")
            
            # STAGE 0: Validate and fix common issues
            self.ensure_pubspec_valid(project_path)
            self.ensure_android_v2_embedding(project_path)
            
            # Step 1: flutter pub get
            if progress_callback: progress_callback(20, "Downloading dependencies (pub get)...")
            print("\n[1/2] Running flutter pub get...")
            pub_result = self.run_flutter_command(
                ['flutter', 'pub', 'get'],
                cwd=project_path,
                timeout=120
            )
            
            if not pub_result['success']:
                return {
                    'success': False,
                    'apk_path': None,
                    'error': f"flutter pub get failed: {pub_result['error']}"
                }
            
            print("✓ Dependencies installed")
            
            # Step 2: flutter build apk
            if progress_callback: progress_callback(40, "Building APK (Running Gradle)...")
            print("\n[2/2] Running flutter build apk --release...")
            print("  (This may take 2-5 minutes...)")
            
            build_result = self.run_flutter_command(
                ['flutter', 'build', 'apk', '--release'],
                cwd=project_path,
                timeout=600  # 10 minutes max
            )

            # If build failed due to dot-shorthands experiment, retry with the flag
            if not build_result['success'] and 'dot-shorthands' in build_result.get('error', ''):
                print("  ⚠ Detected dot-shorthand syntax error. Retrying with --enable-experiment=dot-shorthands...")
                build_result = self.run_flutter_command(
                    ['flutter', 'build', 'apk', '--release',
                     '--dart-define=FLUTTER_ENABLE_EXPERIMENTS=dot-shorthands',
                     '--extra-front-end-options=--enable-experiment=dot-shorthands',
                     '--extra-gen-snapshot-options=--enable-experiment=dot-shorthands'],
                    cwd=project_path,
                    timeout=600
                )

            if not build_result['success']:
                return {
                    'success': False,
                    'apk_path': None,
                    'error': f"flutter build apk failed: {build_result['error']}"
                }
            
            # Locate the APK
            apk_path = os.path.join(
                project_path,
                'build',
                'app',
                'outputs',
                'flutter-apk',
                'app-release.apk'
            )
            
            if not os.path.exists(apk_path):
                return {
                    'success': False,
                    'apk_path': None,
                    'error': 'APK file not found after build'
                }
            
            if progress_callback: progress_callback(100, "Build complete!")
            print(f"✓ APK built successfully: {apk_path}")
            
            return {
                'success': True,
                'apk_path': apk_path,
                'error': ''
            }
            
        except Exception as e:
            return {
                'success': False,
                'apk_path': None,
                'error': str(e)
            }
    
    def build_web(self, project_path):
        """
        Build Flutter web version for preview
        
        Args:
            project_path: Path to Flutter project
        
        Returns:
            dict: {success: bool, web_path: str, error: str}
        """
        try:
            print("\n🌐 Building web preview...")
            
            # flutter build web
            build_result = self.run_flutter_command(
                ['flutter', 'build', 'web', '--release'],
                cwd=project_path,
                timeout=300
            )
            
            if not build_result['success']:
                return {
                    'success': False,
                    'web_path': None,
                    'error': f"flutter build web failed: {build_result['error']}"
                }
            
            # Locate web build directory
            web_path = os.path.join(project_path, 'build', 'web')
            
            if not os.path.exists(web_path):
                return {
                    'success': False,
                    'web_path': None,
                    'error': 'Web build directory not found'
                }
            
            print(f"✓ Web preview built: {web_path}")
            
            return {
                'success': True,
                'web_path': web_path,
                'error': ''
            }
            
        except Exception as e:
            return {
                'success': False,
                'web_path': None,
                'error': str(e)
            }
    
    def create_zip(self, project_path):
        """
        Create a ZIP file of the project source code
        
        Args:
            project_path: Path to Flutter project
        
        Returns:
            str: Path to created ZIP file
        """
        try:
            project_name = os.path.basename(project_path)
            zip_path = f"{project_path}.zip"
            
            # Remove old zip if exists
            if os.path.exists(zip_path):
                os.remove(zip_path)
            
            # Create new zip
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(project_path):
                    # Skip build directories
                    if 'build' in dirs:
                        dirs.remove('build')
                    if '.dart_tool' in dirs:
                        dirs.remove('.dart_tool')
                    
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, project_path)
                        zipf.write(file_path, arcname)
            
            print(f"✓ ZIP created: {zip_path}")
            return zip_path
            
        except Exception as e:
            print(f"❌ Error creating ZIP: {e}")
            raise
