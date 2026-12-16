#!/usr/bin/env python3
"""AÖF paneli için bağımsız Telegram bildirimleri. Python standart kütüphanesi."""
import argparse
import json
import os
import random
import sys
from datetime import datetime, date
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

TZ = ZoneInfo('Europe/Istanbul')
START = date(2026, 12, 16)
PLAN = [
    ('Pazartesi', 'İktisada Giriş I', [
        'Temel kavramları oturtman, finalde birbirine benzeyen seçenekleri ayırmanı kolaylaştırır.',
        'İktisatta konular birbirine bağlı. Bugünkü eksikleri kapatmak sonraki üniteleri daha anlaşılır yapar.',
        'Grafikleri ve neden-sonuç ilişkilerini tekrar etmek, ezberden daha sağlam bir hazırlık sağlar.']),
    ('Salı', 'Genel İşletme', [
        'İşletme kavramlarını birbirinden ayırarak finalde karıştırdığın soruları azaltabilirsin.',
        'Bugün üniteyi okuyup çıkmış sorularla pekiştirirsen bu dersi geride bırakmaya yaklaşırsın.',
        'Tanımları örneklerle eşleştirmek, sınavda doğru seçeneği daha hızlı bulmanı sağlar.']),
    ('Çarşamba', 'Atatürk İlkeleri ve İnkılap Tarihi I', [
        'Olayları tarih sırasıyla ve neden-sonuç ilişkisiyle öğrenmek finalde işini kolaylaştırır.',
        'Bugün karıştırdığın olayları kısa bir zaman çizelgesine dök. Bu ders bir sonraki mezuniyet adımın.',
        'Kongreleri, kararları ve gelişmeleri birbirinden ayırmak için düzenli tekrar gerekli.']),
    ('Perşembe', 'Türk Dili I', [
        'Dil bilgisi kurallarını örnek sorularla pekiştirmek finalde gereksiz yanlışları azaltır.',
        'Bugün kısa konu tekrarı ve soru çözümüyle eksiklerini tespit edebilirsin.',
        'Kavramları birbirinden ayırarak öğrenmek, Türk Dili sınavında zaman kazandırır.']),
    ('Cuma', 'Atatürk İlkeleri ve İnkılap Tarihi I', [
        'Çarşamba öğrendiklerini yeniden hatırlamak ve eksikleri tamamlamak bilgiyi kalıcı hale getirir.',
        'Bu ikinci çalışma günü tarih dersindeki zayıf konuları toparlamak için ayrıldı.',
        'Çıkmış sorulardaki yanlışlarını incele; aynı konuyu finalde yeniden kaçırma.']),
    ('Cumartesi', 'Genel Tekrar ve Türk Dili I', [
        'Haftanın konularını yeniden hatırlamak, unutmaya başladığın bilgileri ortaya çıkarır. Türk Dili sorularıyla günü tamamla.',
        'Bugün eksik üniteleri gözden geçirip Türk Dili I sorularına ağırlık verebilirsin.',
        'Hafta boyunca yaptığın yanlışları toparla; Türk Dili I ile düzenli tekrarını sürdür.']),
    ('Pazar', 'Soru çözümü, deftere not yazımı / dinlenme', [
        'Enerjin varsa yanlışlarını deftere geçir ve kısa bir karma test çöz. Dinlenmeye ihtiyacın varsa bu da planın bir parçası.',
        'İstersen hafta boyunca zorlandığın konulardan birkaç soru çöz. Yorulduysan dinlen ve yeni haftaya hazırlan.',
        'Bugün isteğe bağlı: kısa notlar alabilir, sorular çözebilir veya enerjini toparlayabilirsin.'])
]
# Farklı konular ve anlatım biçimleri; her gövde ayrı yazılmıştır.
QUOTES = [
    'ESOS’taki kepçe işi hayatının tamamı olmak zorunda değil. Bugün öğrendiğin bir konu, başka bir hayat kurma çabanın parçası.',
    'Bir gün iş çıkışında ders çalışmak zorunda kalmadan eve döneceksin. O gün için bugün kendine yatırım yap.',
    'Mezuniyet bir anda gelmeyecek. Geçilen dersler, tamamlanan üniteler ve sabırla birikecek.',
    'Yorgunluğun gerçek, hedefin de gerçek. Bugün ikisine de saygı göster: kısa ama verimli bir çalışma yap.',
    'İktisat kitabındaki zor bir kavramı anlamak, gelecekte önüne çıkacak zor işlerin de üstesinden gelebileceğini hatırlatır.',
    'Bir vardiyanın bitmesini beklemek yerine geleceğinin değişmesi için elinden geleni yapabilirsin.',
    'Kepçeyi bir gün bırakıp yeni bir işe başlamak istiyorsun. Bunun için bugün kontrol edebildiğin şey derslerin.',
    '85 puanlık KPSS hedefi, henüz mezun olmadan geliştirdiğin çalışma alışkanlığıyla daha ulaşılabilir olur.',
    'Final salonunda kendine güvenmek istiyorsan bugün anlamadığın konuyu bul. Onu çözmek büyük bir kazanç.',
    'Her gün mükemmel geçmeyecek. Önemli olan aksayan bir günün bütün haftayı belirlemesine izin vermemek.',
    'Ders çalışmak bazen bir çıkış kapısı inşa etmek gibidir. Her küçük emek o kapıyı biraz daha sağlamlaştırır.',
    'Bir testte yanlış yapmak kötü haber değil; hangi konuyu tekrar etmen gerektiğini gösteren bir işaret.',
    'Gelecekte istediğin çalışma düzenini düşün. Bugünkü emeğin, o düzeni kurabilmek için attığın adımlardan biri.',
    'ESOS’ta öğrendiğin dayanıklılığı şimdi derslerine taşı. İşte gösterdiğin sabrın bir kısmını kendi hedeflerine ayır.',
    'Notların seni tanımlamaz. Ama düzenli hazırlık, sınavdaki seçeneklerini artırabilir.',
    'Bugün çok fazla vaktin olmayabilir. Yirmi dakikalık odaklanma da bir ilerlemedir.',
    'Ders programını açtığında gördüğün satırlar bir yük değil, tamamlanabilir görevler. Sıradakinden başla.',
    'Kamuya geçmek istiyorsun; lisans diploman bu yolun önemli duraklarından biri. Bir dersi daha temizlemeye odaklan.',
    'Akşam telefonda kaydırarak geçen zamanın küçük bir bölümünü geleceğin için ayırabilirsin.',
    'Bir konuyu kendi cümlelerinle anlatabildiğinde gerçekten ilerlediğini hissedeceksin.',
    'Bugün hangi ünitenin bittiğini sen belirleyebilirsin. Geçmişteki aksaklıkları değiştirmek zorunda değilsin.',
    'Kepçe başında geçirdiğin yıllar, bundan sonraki yıllarının da aynı olacağı anlamına gelmez.',
    'Çalışmak için motivasyonun en yüksek olduğu anı bekleme. Başlamak da motivasyon oluşturabilir.',
    'Bir sayfa, bir kavram, bir soru. Büyük hedefleri bugün yönetilebilir parçalara böl.',
    'Mezuniyet belgeni aldığın günü düşün. Oraya giden yolun bir kısmı şu an önündeki derslerden geçiyor.',
    'Bazen hız değil yön önemlidir. Bir önceki haftadan daha hazırlıklıysan doğru yöndesin.',
    'İşten sonra kendine ayırdığın zamanı yalnızca dinlenmekle değil, imkânın olduğunda öğrenmekle de değerlendirebilirsin.',
    'Bugünkü sınav hazırlığın, ileride KPSS çalışırken kullanabileceğin bir disiplin oluşturuyor.',
    'Anlamadığın bir konuyu geçiştirmek yerine üzerinde birkaç dakika dur. Finalde o dakikaların karşılığı olabilir.',
    'Hayatını değiştirmek için her şeyi aynı gün başarman gerekmiyor. Bugünkü küçük görevi bitirmen yeterli bir başlangıç.',
    'ESOS’tan ayrılma hedefinin takvimi değişebilir; ama bugün tamamladığın bir ünite gerçek ilerlemedir.',
    'Düzenli bir çalışma planı, son geceye bırakılan onlarca konudan daha güvenilir bir yol arkadaşıdır.',
    'Her yanlış sorunun altında bir eksik bilgi bulunabilir. O bilgiyi bulduğunda bir sonraki denemeye daha hazırlıklı girersin.',
    'Kendine daha iyi çalışma koşulları istemen çok doğal. Şu an eğitimine verdiğin emek bu hedefi destekliyor.',
    'Bugün bitirdiğin bir ders görevi, yarının yükünü hafifletebilir.',
    'Ders kitabını açmak küçük bir hareket gibi görünür. Uzun vadede sonuçları küçük olmak zorunda değil.',
    'KPSS puanı için tek başına hayal kurmak yetmez; şimdiden düzenli öğrenme alışkanlığı oluşturmak değerli.',
    'Notlarını başkalarıyla değil, kendi önceki durumunla karşılaştır. Gelişim orada görünür.',
    'İş yerindeki zor bir günün ardından bile seçebileceğin küçük bir hedef var: bir konuyu anlamak.',
    'Mezuniyet uzak görünüyorsa yalnızca bu haftanın planına bak. Önce bugünü tamamla.',
    'Tekrar etmek zaman kaybı değil. Öğrendiğin bilgileri sınav anında hatırlamanı kolaylaştırır.',
    'Bir sonraki çalışma hayatında daha fazla seçeneğinin olması için bugün üniversite eğitimini sürdürüyorsun.',
    'İş ve okul arasında zaman yaratmak kolay değil. Bu yüzden az da olsa yaptığın düzenli çalışma değerli.',
    'Sınavdan önce en iyi hazırlık, bugün bilmediğini fark edip öğrenmektir.',
    'Ders programındaki boş kutucuk bir yargı değil. Henüz tamamlanmamış bir görev.',
    'Yemek dağıtımından başka bir kariyere geçmek için istediğin diplomanın peşindesin. Bu hedefi günlük adımlarla destekle.',
    'Kendine gerçekçi bir hedef koy: bir üniteyi baştan sona anlamak, üç üniteyi yüzeysel okumaktan faydalı olabilir.',
    'Bir soruyu doğru cevaplamak kadar neden doğru olduğunu bilmek de final için önemlidir.',
    'Bugün öğrendiklerinin tamamını hemen hatırlamayabilirsin. Aralıklı tekrar bunun için var.',
    'Çalışma hayatında yeni bir başlangıç istiyorsan, bugün kendine ayırdığın ders vakti iyi bir hazırlık.',
    'Vize geride kaldı. Şimdi final için hangi bilgileri geliştirebileceğine bak.',
    'Gelecekteki iş hayatınla ilgili tek bir yol yok. Eğitimini tamamlamak seçeneklerini çoğaltabilir.',
    'Bir günün verimsiz geçmesi bütün dönemin kaybedildiği anlamına gelmez. Plana geri dönmek yeterli.',
    'Kitapta zorlandığın yerleri işaretle. Bir sonraki tekrarın nereden başlayacağını böylece bilirsin.',
    'İş yerinde başkalarına ayırdığın emeğin yanında bugün kendin için de bir şey yap.',
    'Hedefin sadece yüksek puan değil; dersleri bitirip bir sonraki aşamaya geçebilmek.',
    'Sınavda çıkan bir soruyu daha önce çalıştığın için tanımak güzel bir his. O fırsatı bugünden oluştur.',
    'Finale hazırlanmak, bütün gün masa başında oturmak demek değil. Kısa ve dikkatli çalışma da işe yarar.',
    'Bir ünitenin tamamlandı işaretini görmek, emeğinin somut bir kaydıdır.',
    'Kepçe işinden çıkmak istemen sana yön veriyor. Bu yönü sürdürülebilir bir çalışma planına dönüştür.',
    'Bugünkü dersin gelecekteki tüm sorunları çözmeyecek. Ama eğitimini tamamlamana bir katkı sağlayabilir.',
    'Dün yapamadığın bir konuya bugün yeniden bakabilirsin. Öğrenmenin takvimde tek bir şansı yok.',
    'Soru çözümünden sonra yanlışlarını incelemek, yalnızca çok soru çözmekten daha öğretici olabilir.',
    'Mezuniyetten sonra askerlik ve KPSS planın var. Şimdilik sıradaki aşama olan derslerine odaklan.',
    'Bir işi bitirmenin verdiği rahatlığı hatırla. Bugünkü küçük akademik görev de aynı duyguyu yaşatabilir.',
    'Kendini sürekli zorlamak yerine düzen kur. Dinlenmek ve çalışmak aynı planın iki parçası olabilir.',
    'Bugünün bilgisi yarının tekrarını kolaylaştırır. Öğrenme böyle katman katman ilerler.',
    'Zor konuyu görmekten çekinme. Zaten hazırlığın amacı sınavdan önce neyi bilmediğini bulmak.',
    'ESOS’tan sonra nasıl bir iş hayatı istediğini biliyorsun. Bugünkü çalışman o hedef için kullanabileceğin araçlardan biri.',
    'Gelecek ayki Berkay, bugün düzgün tuttuğun kısa notlardan faydalanabilir.',
    'Telefonunu bir süre sessize alıp yalnızca tek bir konuya dikkat vermek iyi bir başlangıç olabilir.',
    'Bir sınav sonucunu değiştirmek elinde değil; ama bir sonraki sınava nasıl hazırlanacağını etkileyebilirsin.',
    'İşten ayrılacağın günü düşünmek güzel. Bugünkü dersini tamamlamak ise o hayali somut bir plana bağlar.',
    'Bildiğin konuları da kısa aralıklarla hatırla; sınavda güven veren şey yalnızca yeni bilgi değildir.',
    'Bir kavramı defterine örneğiyle yaz. Okuduğun şeyi kullanmaya başladığında öğrenme derinleşebilir.',
    'Kendine karşı sabırlı ol. İşle üniversiteyi beraber yürütürken istikrarlı olmak başlı başına önemli.',
    'İlerleme her zaman büyük sıçramalarla olmaz. Bir önceki testteki iki yanlışı düzeltmek de ilerlemedir.',
    'Bugünkü çalışma planını bitirince kendine dinlenme hakkı tanı. Bu düzeni uzun süre sürdürebilmek önemli.',
    'ESOS’ta geçirdiğin mesai senin bütün geleceğin değil. Kendine yeni yollar açmak için öğrenmeye devam et.',
    'Finalde hangi soruların geleceğini bilemezsin. Bu nedenle farklı konuları düzenli tekrar etmek daha sağlam bir strateji.',
    'Bir gün geriye baktığında yalnızca puanlarını değil, vazgeçmeden kurduğun düzeni de hatırlayabilirsin.',
    'Çalışma tablosunu gözden geçir: hangi ders eksik kaldı, hangisi ilerledi? Bir sonraki adımı buna göre seç.',
    'Kendi hayatın için verdiğin emek, başkalarına yetişmeye çalıştığın emek kadar kıymetli.',
    'Bugün yeni bir şey öğrenmek için kusursuz bir gün olmasına gerek yok. Küçük bir fırsat yeter.',
]
ENDINGS = [
    'Şu an enerjin varsa küçük bir başlangıç yap.',
    'Müsait olduğunda bir konuyu kendi cümlelerinle özetle.',
    'Kendine uygun bir çalışma aralığı belirle.',
    'Bugünkü planını açıp sıradaki adımı seç.',
    'Bir sonraki fırsatta birkaç soru çöz ve yanlışlarını incele.',
    'Çalışma bittiğinde panelindeki kaydı işaretlemeyi unutma.',
    'Notlarını kısa tut, anlamaya odaklan.',
    'Mola gerekiyorsa ver; ardından uygun olduğunda devam et.',
    'Hedefine bugün ne kadar yaklaştığını küçük adımlarla ölç.',
    'Şimdi değilse gün içinde kendine uygun bir zaman ayır.'
]

def motivation(now):
    # Tarih ve saat yuvasına göre, rastgele tekrar yerine belirlenebilir bir sıra.
    # 15 gündüz yuvası/gün; 84 x 10 farklı gövde-kapanış birleşimi.
    slot = max(0, min(14, now.hour - 8))
    index = (now.date() - START).days * 15 + slot
    rng = random.Random(20261216)
    order = list(range(len(QUOTES)))
    rng.shuffle(order)
    q = QUOTES[order[index % len(order)]]
    ending = ENDINGS[(index // len(order) + index % len(order)) % len(ENDINGS)]
    return '🎯 BERKAY | MOTİVASYON\n\n' + q + '\n\n' + ending


def daily(now):
    weekday, subject, reasons = PLAN[now.weekday()]
    reason = reasons[((now.date() - START).days // 7) % len(reasons)]
    months = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık']
    date_text = f'{now.day} {months[now.month-1]} {weekday}'
    next_step = ('Bugün dinlenmeyi seçersen eksik ders sayılmaz.' if now.weekday() == 6 else
                 'Çalışmanı tamamladığında AÖF panelindeki kutucuğu işaretle.')
    return f'📚 BERKAY | GÜNÜN DERSİ\n\n📅 {date_text}\n\n{subject}\n\nNeden çalışmalısın?\n{reason}\n\n{next_step}'


def send(message):
    token = os.environ.get('BOT_TOKEN','').strip()
    chat_id = os.environ.get('CHAT_ID','').strip()
    if not token or not chat_id:
        raise SystemExit('BOT_TOKEN ve CHAT_ID GitHub Actions Secrets alanına eklenmeli.')
    payload = json.dumps({'chat_id': chat_id, 'text': message}, ensure_ascii=False).encode('utf-8')
    req = Request(f'https://api.telegram.org/bot{token}/sendMessage', data=payload, headers={'Content-Type':'application/json'}, method='POST')
    try:
        with urlopen(req, timeout=25) as response:
            result = json.load(response)
        if not result.get('ok'):
            raise SystemExit('Telegram mesajı kabul etmedi. Bot ve sohbet kimliğini kontrol et.')
    except HTTPError as exc:
        # URL içinde token olduğu için ham istisnayı/logu göstermiyoruz.
        raise SystemExit(f'Telegram HTTP {exc.code}. Bot tokenı, chat ID ve bot sohbetini kontrol et.') from None
    except (URLError, TimeoutError, OSError, ValueError):
        raise SystemExit('Telegram bağlantısı veya yanıtı başarısız.') from None
    print('Telegram bildirimi gönderildi.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['motivation','daily'], required=True)
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--at', help='Test için ISO 8601 tarih/saat; yalnızca --dry-run ile')
    args = p.parse_args()
    if args.at and not args.dry_run:
        p.error('--at yalnızca --dry-run ile kullanılabilir')
    now = datetime.fromisoformat(args.at) if args.at else datetime.now(TZ)
    now = now.replace(tzinfo=TZ) if now.tzinfo is None else now.astimezone(TZ)
    message = daily(now) if args.mode == 'daily' else motivation(now)
    if args.dry_run:
        print(message)
    else:
        url = os.environ.get('PANEL_URL','').strip()
        if url.startswith('https://') and '\n' not in url:
            message += '\n\nAÖF panelin: ' + url
        send(message)

if __name__ == '__main__':
    main()
