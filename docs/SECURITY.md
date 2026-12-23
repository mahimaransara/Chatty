# Chatty ආරක්ෂාව (safety design)

## මූලික තීරණ

- Encryption සහ network code එක [Jami](https://jami.net) වල එකම එකයි. අපි අලුත් encryption එකක් ලියන්නේ නැහැ.
- Chatty ට තමන්ගේ server එකක් නැහැ. Analytics, ads නැහැ.
- Jami version එක `upstream.env` එකේ pin කරලා තියෙනවා. Jami security fix දැම්මම ඒක update කරන්න ඕන.

## මේ වෙනකොට වෙනස් කරපු දේවල්

| වෙනස | හේතුව |
| --- | --- |
| Screenshot සහ screen recording block (default on) | Chat එක phone එකෙන් capture වීම අඩු කරන්න |
| Link preview off | Preview එකක් ගන්නකොට ඒ website එකට ඔයාගේ IP address එක පේනවා |
| Huawei SDK අයින් කළා | Closed-source code අඩු කරන්න |
| Firebase නැති build එකක් (noPush) | Google push service එකට සම්බන්ධ වෙන්නේ නැහැ |

නොදන්නා අයගෙන් calls Jami core එකේ දැනටමත් default off.

## ආරක්ෂා නොවන දේවල්

- Phone එකම hack වුණොත් හෝ unlock phone එකක් කෙනෙක් ගත්තොත්.
- අනිත් කෙනා වෙන phone එකකින් photo ගැනීම හෝ message save කිරීම.
- IP address: direct connection එකේදී අනිත් user ට, සහ Jami public servers (bootstrap, TURN, name server, push proxy) වලට පේන්න පුළුවන්. ඒ servers අපේ නෙවෙයි.
- Username එකක් register කළොත් ඒක public name server එකක ස්ථිරවම තියෙනවා.
- Notifications: මේ test build එකේ push නැහැ. App එක background එකේ නැවතුණොත් message ප්‍රමාද වෙනවා.

## තාම පරීක්ෂා කරලා නැති දේවල්

- Phone එකේ save වෙන messages app එක වෙනම encrypt කරනවද කියන එක.
- Chatty build එකේ independent security audit එකක් නැහැ.

## Play Store එකට කලින් අනිවාර්යයෙන් කරන්න ඕන

- [ ] අපේම icon එක (දැනට තියෙන්නේ Jami icon)
- [ ] App එකේ Jami නම, links, donate තැන් අයින් කිරීම
- [ ] Release signing key (repository එකට දාන්නේ නැහැ)
- [ ] Debug නොවන release build
- [ ] Terms, Report, Block, privacy policy, child safety page
- [ ] Default servers පාවිච්චි කිරීමට Jami project එකේ කොන්දේසි බැලීම
