"""Optional browser smoke test against disposable LOCAL D1. Requires Python Playwright and Chromium."""
import os,datetime,tempfile
from pathlib import Path
tmp=Path(tempfile.gettempdir())
from playwright.sync_api import sync_playwright
base=os.environ.get('BB_TEST_URL','http://127.0.0.1:8787')
assert base.startswith(('http://127.0.0.1:','http://localhost:'))
with sync_playwright() as p:
 args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']
 if os.environ.get('BB_SINGLE_PROCESS'):args.append('--single-process')
 engine=os.environ.get('BB_BROWSER','chromium');b=getattr(p,engine).launch(**({'executable_path':os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),'args':args} if engine=='chromium' else {}))
 page=b.new_page(viewport={'width':1440,'height':900},color_scheme='light')
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base);page.wait_for_selector('.hero-photo');page.wait_for_timeout(700)
 assert page.locator('.hero-photo').evaluate('(x)=>x.complete && x.naturalWidth>0')
 assert page.locator('.hero-star').count()==1
 assert page.locator('html').get_attribute('data-theme')=='light';page.screenshot(path=str(tmp/'bb31-light.png'));page.get_by_role('button',name='Switch light or dark theme').click();assert page.locator('html').get_attribute('data-theme')=='dark';page.screenshot(path=str(tmp/'bb31-dark.png'))
 page.goto(base+'/services');assert page.locator('.menu-card').count()>=137
 page.locator('#service-search').fill('pedicure');assert page.locator('.menu-card:visible').count()>=4
 page.set_viewport_size({'width':390,'height':844});page.goto(base);page.wait_for_timeout(600)
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),page.evaluate('document.documentElement.scrollWidth')
 page.screenshot(path=str(tmp/'bee3-mobile.png'),full_page=True)
 page.get_by_role('button',name='Toggle menu').click();assert page.locator('#main-nav').is_visible()
 page.goto(base+'/ta');assert page.locator('html').get_attribute('lang')=='ta'
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
 page.goto(base+'/admin');page.wait_for_selector('input[type="password"]');page.locator('input[type="password"]').fill(os.environ['BB_TEST_PASSWORD']);page.get_by_role('button',name='Sign in').click();page.wait_for_selector('.metric-grid')
 page.set_viewport_size({'width':1440,'height':900});page.get_by_role('button',name='Availability calendar',exact=True).click();page.wait_for_selector('.calendar-admin .day')
 date=(datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date()+datetime.timedelta(days=2)).isoformat()
 if date[:7]!=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().isoformat()[:7]:
  page.get_by_role('button',name='Next month').click()
 cell=page.locator('.day[aria-label^="'+date+' "]');cell.wait_for();page.wait_for_timeout(450)
 cell.click();page.wait_for_selector('.time-picker');assert page.get_by_role('button',name='Close this date').is_visible()
 page.screenshot(path=str(tmp/'bee3-calendar-admin.png'))
 page.get_by_role('button',name='Business & SEO',exact=True).click();page.get_by_role('button',name='Theme & animations',exact=True).click();page.wait_for_selector('input[type=color]');assert page.locator('input[type=color]').count()>=7
 page.screenshot(path=str(tmp/'bee3-theme-admin.png'))
 page.get_by_role('button',name='Page text (EN / TA)',exact=True).click();assert page.locator('.editor-copy-row').count()>0
 page.goto(base+'/book');page.wait_for_selector('.booking-form');page.wait_for_timeout(600)
 if date[:7]!=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().isoformat()[:7]:page.get_by_role('button',name='Next month').click()
 page.locator('.day-open[aria-label^="'+date+' "]').click();page.locator('.time-grid button').first.click()
 page.locator('.booking-option input').nth(0).check();page.locator('.booking-option input').nth(1).check()
 page.get_by_label('Your name').fill('Synthetic browser booking');page.get_by_label('WhatsApp number').fill('98765abc43210');assert page.get_by_label('WhatsApp number').input_value().isdigit();page.get_by_label('WhatsApp number').fill('9876543210');page.locator('.booking-form .check input').check()
 page.screenshot(path=str(tmp/'bee3-booking-desktop.png'),full_page=True)
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2'),page.evaluate('document.documentElement.scrollWidth')
 page.screenshot(path=str(tmp/'bee3-booking-mobile.png'),full_page=True)
 page.get_by_role('button',name='Confirm appointment').click();page.wait_for_selector('.booking-success');assert 'confirmed' in page.locator('.booking-success').inner_text().lower()
 assert not errors,errors
 b.close()
 print('PASS browser desktop/mobile, image loading, React Bits hydration, service filter, mobile navigation, Tamil route, admin login/calendar/theme/copy editor and multi-service booking confirmation')
