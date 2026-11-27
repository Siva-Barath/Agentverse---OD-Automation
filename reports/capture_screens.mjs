import { chromium } from './tools/node_modules/playwright/index.mjs';
import { createServer } from '../frontend/node_modules/vite/dist/node/index.js';
import { resolve } from 'node:path';
import { writeFile } from 'node:fs/promises';

const root = resolve(import.meta.dirname, '..');
process.chdir(resolve(root,'frontend'));
const server = await createServer({root:resolve(root,'frontend'),server:{host:'127.0.0.1',port:5197,strictPort:true}});
await server.listen();
let browser;
try {
  browser = await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
  const context = await browser.newContext({viewport:{width:1440,height:1000},deviceScaleFactor:1.5,timezoneId:'Asia/Kolkata'});
  const page = await context.newPage();
  const errors=[];
  page.on('pageerror', e=>errors.push(e.message));
  const stamp = new Date().toISOString();
  const base = {student_name:'Demo Student',student_year:'2nd Year',event_type:'hackathon',event_date_start:'2026-11-20T00:00:00',event_date_end:'2026-11-20T00:00:00',created_at:stamp,organizer:'Demo Event Committee',verification_status:'verified',eligibility_status:'eligible',od_category:'external',is_team:false,flags:[]};
  const requests = [
    {...base,id:3,event_name:'AI Innovation Workshop',status:'pending_approval',current_approver_role:'class_advisor'},
    {...base,id:2,event_name:'Campus Project Expo',event_type:'other',status:'approved',od_category:'internal',time_option:'half_day',time_start:'Morning Session (FN)'},
    {...base,id:1,event_name:'Intercollege Technical Symposium',event_type:'paper_presentation',status:'rejected'},
  ];
  await page.route('**/api/**',async route=>{
    const path=new URL(route.request().url()).pathname;
    let data=[];
    if(path.startsWith('/api/status/')) data=requests;
    if(path==='/api/requests') data=[requests[0]];
    if(path==='/api/notifications') data=[{id:1,message:"Your OD request for 'Campus Project Expo' has been fully approved.",is_read:false,created_at:stamp}];
    if(path.startsWith('/api/audit/')) data=[{id:1,event:'document_verified',actor_name:'system',timestamp:stamp},{id:2,event:'policy_checked',actor_name:'system',timestamp:stamp}];
    await route.fulfill({json:data});
  });
  const shot = async(name)=>{await page.waitForTimeout(500);await page.screenshot({path:resolve(root,'reports/assets/'+name+'.png')});};
  await page.goto('http://127.0.0.1:5197/login');
  await shot('screen_login');
  await page.evaluate(()=>{localStorage.setItem('user',JSON.stringify({id:1,name:'Demo Student',role:'student',department:'AI & DS'}));localStorage.setItem('token','synthetic-report-token');});
  await page.goto('http://127.0.0.1:5197/dashboard');
  await page.getByText('AI Innovation Workshop').waitFor();
  await shot('screen_dashboard');
  await page.goto('http://127.0.0.1:5197/submit');
  await page.locator('input[type=text]').first().fill('AI Innovation Workshop');
  await shot('screen_submit');
  await page.locator('main').evaluate(el=>el.scrollTo(0,el.scrollHeight));
  await shot('screen_submit_lower');
  await page.goto('http://127.0.0.1:5197/pass');
  await page.getByText('Campus Project Expo').waitFor();
  await shot('screen_myod');
  await page.evaluate(()=>localStorage.setItem('user',JSON.stringify({id:2,name:'Demo Advisor',role:'class_advisor',department:'AI & DS'})));
  await page.goto('http://127.0.0.1:5197/approver');
  await page.getByText('AI Innovation Workshop').waitFor();
  await page.locator('button').filter({has:page.locator('svg.lucide-chevron-down')}).first().click();
  await shot('screen_approver');
  await writeFile(resolve(root,'reports/screenshot_results.json'),JSON.stringify({screenshots:6,errors,data:'synthetic fixtures rendered by unchanged application UI'},null,2));
  console.log(JSON.stringify({screenshots:6,errors}));
} finally { if(browser) await browser.close(); await server.close(); }
