import asyncio
import csv
import re
import argparse
import random
import math
from typing import Optional, Tuple
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError


def wa_search_number(phone: str) -> str:
    digits = "".join(ch for ch in phone if ch.isdigit())

    if digits.startswith("01") and len(digits) >= 11:
        digits = digits[1:]  

    if digits.startswith("20"):
        pass
    elif digits.startswith("1") and len(digits) >= 10:
        digits = "20" + digits
    else:
        if digits.startswith("0") and len(digits) >= 11:
            digits = digits[1:]
        if digits.startswith("1") and len(digits) >= 10 and not digits.startswith("20"):
            digits = "20" + digits

    return "+" + digits


def spaced_digits_regex(search_value: str) -> re.Pattern:
    digits = "".join(ch for ch in search_value if ch.isdigit())
    pattern = r"\+?\s*" + r"\s*".join(list(digits))
    return re.compile(pattern)


class MouseTracker:
    """Track mouse position since Playwright doesn't expose it directly"""
    def __init__(self):
        self.x = 0
        self.y = 0
    
    def update(self, x: int, y: int):
        self.x = x
        self.y = y


async def human_mouse_move(page, mouse_tracker: MouseTracker, start_x: int, start_y: int, end_x: int, end_y: int):
    """Simulate human-like mouse movement with bezier curve"""
    # Update tracker
    mouse_tracker.update(start_x, start_y)
    
    control_points = []
    
    # Add some random control points for realistic movement
    for i in range(random.randint(1, 3)):
        offset_x = random.randint(-50, 50)
        offset_y = random.randint(-50, 50)
        progress = random.random()
        cp_x = start_x + (end_x - start_x) * progress + offset_x
        cp_y = start_y + (end_y - start_y) * progress + offset_y
        control_points.append((cp_x, cp_y))
    
    # Simulate the movement in small steps
    steps = random.randint(20, 40)
    for step in range(steps + 1):
        t = step / steps
        
        # Bezier curve calculation
        if control_points:
            # Quadratic bezier if we have control points
            if len(control_points) == 1:
                x = (1 - t)**2 * start_x + 2 * (1 - t) * t * control_points[0][0] + t**2 * end_x
                y = (1 - t)**2 * start_y + 2 * (1 - t) * t * control_points[0][1] + t**2 * end_y
            else:
                # Higher order bezier
                x = start_x
                y = start_y
                n = len(control_points)
                for i in range(n):
                    binomial = math.comb(n, i) if hasattr(math, 'comb') else math.factorial(n) // (math.factorial(i) * math.factorial(n - i))
                    x += binomial * (1 - t)**(n - i) * t**i * control_points[i][0]
                    y += binomial * (1 - t)**(n - i) * t**i * control_points[i][1]
        else:
            # Linear movement with small random deviations
            x = start_x + (end_x - start_x) * t + random.randint(-2, 2)
            y = start_y + (end_y - start_y) * t + random.randint(-2, 2)
        
        await page.mouse.move(x, y)
        mouse_tracker.update(x, y)
        await asyncio.sleep(random.uniform(0.001, 0.003))  # Very small delay for smooth movement
    
    # Final movement to exact position
    await page.mouse.move(end_x, end_y)
    mouse_tracker.update(end_x, end_y)
    await asyncio.sleep(random.uniform(0.05, 0.1))


async def human_click(page, element, mouse_tracker: MouseTracker, delay_before: float = None, delay_after: float = None):
    """Simulate human-like click with mouse movement"""
    # Get element bounding box
    box = await element.bounding_box()
    if not box:
        # Fallback to normal click if we can't get bounding box
        await element.click()
        return
    
    # Calculate click position (with small random offset)
    click_x = box['x'] + box['width'] * random.uniform(0.3, 0.7)
    click_y = box['y'] + box['height'] * random.uniform(0.3, 0.7)
    
    # Move mouse to element with human-like movement
    await human_mouse_move(page, mouse_tracker, mouse_tracker.x, mouse_tracker.y, click_x, click_y)
    
    # Random delay before click
    if delay_before is None:
        delay_before = random.uniform(0.05, 0.2)
    await asyncio.sleep(delay_before)
    
    # Click with random duration
    await page.mouse.down()
    await asyncio.sleep(random.uniform(0.02, 0.05))  # Hold click briefly
    await page.mouse.up()
    
    # Random delay after click
    if delay_after is None:
        delay_after = random.uniform(0.1, 0.3)
    await asyncio.sleep(delay_after)


async def random_human_delay(min_seconds: float = 0.5, max_seconds: float = 2.0):
    """Add random delay to simulate human thinking/reading time"""
    delay = random.uniform(min_seconds, max_seconds)
    await asyncio.sleep(delay)


async def random_scroll(page):
    """Randomly scroll a bit to simulate human behavior"""
    if random.random() < 0.3:  # 30% chance to scroll
        scroll_amount = random.randint(-200, 200)
        await page.mouse.wheel(0, scroll_amount)
        await asyncio.sleep(random.uniform(0.2, 0.5))


async def get_group_member_input(page):
    
    inp_space = page.locator('input[placeholder=" "]').first
    try:
        if await inp_space.is_visible():
            return inp_space
    except Exception:
        pass

    
    inp_normal = page.locator('input[placeholder="Search name or number"]').first
    try:
        if await inp_normal.is_visible():
            return inp_normal
    except Exception:
        pass

    # Fallback
    inp_any = page.locator('input[type="text"]').first
    await inp_any.wait_for(state="visible", timeout=15000)
    return inp_any


async def type_in_member_box(page, text: str, mouse_tracker: MouseTracker):
    box = await get_group_member_input(page)
    
    # Random scroll before typing
    await random_scroll(page)
    
    # Human-like click on the input box
    await human_click(page, box, mouse_tracker, delay_before=random.uniform(0.1, 0.3))
    
    await box.fill("")
    
    # Human-like typing with random delays
    for char in text:
        await box.type(char, delay=random.randint(30, 80))  # Random typing speed
        # Occasionally pause during typing (like human thinking)
        if random.random() < 0.1:  # 10% chance to pause
            await asyncio.sleep(random.uniform(0.1, 0.3))
    
    # Small delay after typing
    await asyncio.sleep(random.uniform(0.2, 0.5))


async def click_result_by_number(page, search_value: str, mouse_tracker: MouseTracker, timeout_ms: int = 20000) -> bool:
    rx = spaced_digits_regex(search_value)
    candidates = page.locator('[role="button"], [role="listitem"]').filter(has_text=rx)

    try:
        await candidates.first.wait_for(state="visible", timeout=timeout_ms)
        
        # Human-like click on the result
        await human_click(page, candidates.first, mouse_tracker,
                         delay_before=random.uniform(0.1, 0.3),
                         delay_after=random.uniform(0.2, 0.4))
        
        return True
    except Exception:
        return False


async def next_button_visible(page, timeout_ms: int = 4000) -> bool:
    
    next_btn = page.locator('div[role="button"][aria-label="Next"], button[aria-label="Next"]').first
    try:
        await next_btn.wait_for(state="visible", timeout=timeout_ms)
        return True
    except Exception:
        return False


async def add_participants_to_group(members_file: str, group_name: str, limit: Optional[int] = None):
    async with async_playwright() as p:
        # Launch browser with additional anti-detection measures
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-site-isolation-trials',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding',
                '--start-maximized',  # Start maximized for more natural view
            ]
        )
        
        # Create context with human-like viewport and user agent
        context = await browser.new_context(
            viewport={"width": 1366, "height": 768},  # Common resolution
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='en-US',
            timezone_id='America/New_York',
            permissions=['notifications'],
            color_scheme='light'
        )
        
        # Add stealth scripts to hide automation
        await context.add_init_script("""
            // Override the navigator properties
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Override plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // Override languages
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en']
            });
            
            // Mock Chrome runtime
            window.chrome = {
                runtime: {}
            };
            
            // Hide automation痕迹
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
        """)
        
        page = await context.new_page()
        
        # Initialize mouse tracker
        mouse_tracker = MouseTracker()
        # Start mouse at center of screen
        mouse_tracker.update(683, 384)

        await page.goto("https://web.whatsapp.com/")
        
        # Add random mouse movements while waiting for QR
        print("Please scan the QR code to log in...")
        qr_loaded = False
        for i in range(30):  # Try for 30 seconds
            try:
                # Check if already logged in
                if await page.locator('div[aria-label="Search input textbox"]').is_visible():
                    qr_loaded = True
                    break
                
                # Move mouse randomly while waiting
                x = random.randint(100, 1200)
                y = random.randint(100, 700)
                await page.mouse.move(x, y)
                mouse_tracker.update(x, y)
                await asyncio.sleep(1)
                
                # Occasionally move back
                if i % 3 == 0:
                    await page.mouse.move(683, 384)
                    mouse_tracker.update(683, 384)
                    await asyncio.sleep(0.5)
                    
            except Exception:
                await asyncio.sleep(1)
        
        if not qr_loaded:
            await page.wait_for_selector('div[aria-label="Search input textbox"]', timeout=300000)  # 5 minutes timeout
        
        print("Logged in successfully.")
        
        # Random human-like delay before starting
        await random_human_delay(2.0, 4.0)

        # Start group creation with human-like interaction
        try:
            new_chat_btn = page.locator('button[aria-label="New chat"]').first
            await human_click(page, new_chat_btn, mouse_tracker)
        except Exception as e:
            print(f"Could not click New Chat button: {e}")
            # Try alternative selector
            new_chat_btn = page.locator('button[title="New chat"]').first
            await human_click(page, new_chat_btn, mouse_tracker)
        
        await random_human_delay(0.5, 1.5)
        
        try:
            new_group_text = page.get_by_text("New group", exact=True).first
            await human_click(page, new_group_text, mouse_tracker)
        except Exception as e:
            print(f"Could not click New Group: {e}")
            # Try alternative approach
            await page.keyboard.press('Escape')  # Close menu if needed
            await random_human_delay(1.0, 2.0)
            new_chat_btn = page.locator('button[aria-label="New chat"]').first
            await human_click(page, new_chat_btn, mouse_tracker)
            await random_human_delay(0.5, 1.5)
            new_group_text = page.get_by_text("New group", exact=True).first
            await human_click(page, new_group_text, mouse_tracker)
        
        await random_human_delay(1.0, 2.0)

        # Wait for member input to be ready
        try:
            await get_group_member_input(page)
        except Exception as e:
            print(f"Warning: Could not find member input: {e}")

        added_count = 0
        skipped_count = 0
        processed_count = 0

        with open(members_file, newline="", encoding="utf-8") as csvfile:
            reader = csv.DictReader(csvfile)
            
            for row in reader:
                # Check limit if specified
                if limit is not None and processed_count >= limit:
                    print(f"\n⚠️  Limit of {limit} participants reached. Stopping...")
                    break
                    
                phone_raw = (row.get("phone") or "").strip()
                if not phone_raw:
                    continue
                
                processed_count += 1
                search_value = wa_search_number(phone_raw)
                print(f"Processing {processed_count}: {search_value} ...")

                try:
                    # Random delay between processing contacts
                    if processed_count > 1:
                        await random_human_delay(0.3, 1.0)
                    
                    await type_in_member_box(page, search_value, mouse_tracker)
                    await page.wait_for_timeout(random.randint(400, 800))  # Variable wait

                    ok = await click_result_by_number(page, search_value, mouse_tracker, timeout_ms=20000)
                    if not ok:
                        skipped_count += 1
                        print(f"   ✗ Could not find/click row for {search_value}")
                        
                        # Clear the search box on failure
                        try:
                            box = await get_group_member_input(page)
                            await box.fill("")
                            await asyncio.sleep(random.uniform(0.3, 0.6))
                        except:
                            pass
                        continue

                    # Confirm by Next button existence (selection happened)
                    if await next_button_visible(page, timeout_ms=5000):
                        added_count += 1
                        print(f"   ✓ Added {search_value} ({added_count}/{limit if limit else 'unlimited'})")
                    else:
                        skipped_count += 1
                        print(f"   ✗ Clicked {search_value} but selection not confirmed (Next not visible)")

                    # Variable delay between adds
                    await asyncio.sleep(random.uniform(0.5, 1.2))
                    
                    # Occasionally scroll randomly
                    await random_scroll(page)

                except PlaywrightTimeoutError as e:
                    skipped_count += 1
                    print(f"   ✗ Timeout while adding {search_value}: {e}")
                    # Clear search box on timeout
                    try:
                        box = await get_group_member_input(page)
                        await box.fill("")
                    except:
                        pass
                except Exception as e:
                    skipped_count += 1
                    print(f"   ✗ Error while adding {search_value}: {type(e).__name__}: {e}")

        print("\n" + "="*40)
        print("SUMMARY")
        print("="*40)
        print(f"Processed: {processed_count}")
        print(f"Added    : {added_count}")
        print(f"Skipped  : {skipped_count}")
        if limit:
            print(f"Limit    : {limit}")
        print("="*40 + "\n")

        if added_count == 0:
            print("❌ No participants were added, so 'Next' will not appear. Stopping.")
            await context.close()
            await browser.close()
            return

        # Click Next with human-like interaction
        await random_human_delay(1.0, 2.0)
        next_btn = page.locator('div[role="button"][aria-label="Next"], button[aria-label="Next"]').first
        await human_click(page, next_btn, mouse_tracker)
        await random_human_delay(1.0, 1.5)

        # Group name
        try:
            group_input = page.locator('div[aria-label="Group subject (optional)"], div[role="textbox"], div[contenteditable="true"]').first
            await group_input.wait_for(state="visible", timeout=15000)
            await human_click(page, group_input, mouse_tracker)
            
            # Human-like typing for group name
            await group_input.fill("")
            for char in group_name:
                await group_input.type(char, delay=random.randint(40, 100))
                if random.random() < 0.05:  # 5% chance to pause
                    await asyncio.sleep(random.uniform(0.1, 0.3))
            
            await random_human_delay(0.5, 1.0)
        except Exception as e:
            print(f"Warning: Could not set group name: {e}")

        # Create group button
        try:
            create_btn = page.locator(
                'button[aria-label="Create group"], div[role="button"][aria-label="Create group"], button:has-text("Create group"), div[role="button"]:has-text("Create group")'
            ).first
            await create_btn.wait_for(state="visible", timeout=15000)
            
            # Final delay before creating
            await random_human_delay(1.0, 2.0)
            await human_click(page, create_btn, mouse_tracker)

            await page.wait_for_timeout(3000)

            print(f"\n✅ Group '{group_name}' created with {added_count} members!")
            
            # WhatsApp group limit warning
            if added_count > 256:
                print("⚠️  Warning: WhatsApp groups have a maximum of 256 participants.")
                print("   Some members may not have been added due to this limit.")
        except Exception as e:
            print(f"Error creating group: {e}")
            print("Group may not have been created successfully.")
        
        # Final random mouse movements
        for _ in range(3):
            x = random.randint(100, 1200)
            y = random.randint(100, 700)
            await page.mouse.move(x, y)
            mouse_tracker.update(x, y)
            await asyncio.sleep(0.3)

        await context.close()
        await browser.close()


async def main():
    parser = argparse.ArgumentParser(
        description="Add participants from CSV to WhatsApp group with anti-detection measures",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s members.csv "My Group"
  %(prog)s members.csv "Business Group" --limit 50
  %(prog)s --csv contacts.csv --name "Family Chat" --limit 100
  %(prog)s --csv contacts.csv --name "Test Group" --limit 10 --stealth
        """
    )
    
    parser.add_argument(
        "csv_file", 
        nargs="?", 
        default="./unique_phones_with_names.csv",
        help="Path to CSV file containing phone numbers (default: ./unique_phones_with_names.csv)"
    )
    
    parser.add_argument(
        "group_name", 
        nargs="?", 
        default="Chatgpt Business",
        help="Name for the new WhatsApp group (default: Chatgpt Business)"
    )
    
    parser.add_argument(
        "--limit", "-l",
        type=int,
        help="Maximum number of participants to add (optional)"
    )
    
    parser.add_argument(
        "--name", "-n",
        dest="group_name_arg",
        help="Group name (alternative to positional argument)"
    )
    
    parser.add_argument(
        "--csv", "-c",
        dest="csv_file_arg",
        help="CSV file path (alternative to positional argument)"
    )
    
    parser.add_argument(
        "--stealth", "-s",
        action="store_true",
        help="Enable maximum stealth mode (slower but more human-like)"
    )
    
    parser.add_argument(
        "--delay", "-d",
        type=float,
        default=0.5,
        help="Base delay between actions in seconds (default: 0.5)"
    )
    
    args = parser.parse_args()
    
    # Use named arguments if provided, otherwise use positional arguments
    csv_file = args.csv_file_arg if args.csv_file_arg else args.csv_file
    group_name = args.group_name_arg if args.group_name_arg else args.group_name
    
    print("="*60)
    print("WHATSAPP GROUP CREATOR (STEALTH MODE)")
    print("="*60)
    print(f"CSV File    : {csv_file}")
    print(f"Group Name  : {group_name}")
    if args.limit:
        print(f"Limit       : {args.limit} participants")
    if args.stealth:
        print(f"Stealth     : ENABLED")
    print(f"Base Delay  : {args.delay} seconds")
    print("="*60)
    print("Note: This script uses human-like mouse movements and delays")
    print("      to prevent detection and blocking.")
    print("="*60)
    
    confirm = input("\nProceed with group creation? (y/N): ").strip().lower()
    if confirm not in ['y', 'yes']:
        print("Operation cancelled.")
        return
    
    await add_participants_to_group(csv_file, group_name, args.limit)


if __name__ == "__main__":
    asyncio.run(main())