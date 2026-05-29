import { readFileSync, writeFileSync } from 'fs';
import { join } from 'path';

const composerPath = "c:\\Users\\Kiet\\Auto-Create-Video\\src\\render\\html-composer.ts";
const stylesPath = "c:\\Users\\Kiet\\Auto-Create-Video\\src\\render\\templates\\styles.css";

function clean(path) {
    let content = readFileSync(path, 'utf8');
    
    const replacements = {
        'Ã¢â€ â‚¬': '──',
        'Ã¢â‚¬â€': '—',
        'Ã¢â€ â€™': '→',
        'Ã°Å¸â€ â€™': '🔒',
        'Ã°Å¸â€œÂ¸': '📸',
        'Ã°Å¸â€ â€”': '🔗',
        'Ã°Å¸â€œÅ ': '📊',
        'Ã¢Å¡Â¡': '⚡',
        'Ã¢Å¾â€': '➔',
        'Ãƒâ€ NG NGHÃ¡Â»â€ ': 'CÔNG NGHỆ',
        'Tin HÃ¡Â»Â c Sao ViÃ¡Â»â€¡t 24h': 'Tin Học Sao Việt 24h',
        'CÃƒâ€šU HÃ¡Â»Å½I': 'CÂU HỎI',
        'HÃƒâ€™NH Ã¡ÂºÂ¢NH THÃ¡Â»Â°C TÃ¡ÂºÂ¾': 'HÌNH ẢNH THỰC TẾ',
        'TRÃ¡Â»Â°C TIÃ¡ÂºÂ¾P': 'TRỰC TIẾP',
        'TIN TÃ¡Â»Â¨C': 'TIN TỨC',
        'CHI TIÃ¡ÂºÂ¾T': 'CHI TIẾT',
        'NGUÃ¡Â»â€™N TRÃƒÂ CH DÃ¡ÂºÂªN': 'NGUỒN TRÍCH DẪN',
        'NguÃ¡Â»â€œn': 'Nguồn',
        'SÃ¡ÂºÂ®P CHIÃ¡ÂºÂ¾U': 'SẮP CHIẾU',
        'Ã¢â€”Â': '●',
        'SAO VIÃ¡Â»â€ T': 'SAO VIỆT',
        'Sao ViÃ¡Â»â€ t': 'Sao Việt'
    };

    for (const [key, val] of Object.entries(replacements)) {
        content = content.split(key).join(val);
    }

    if (path.endsWith('styles.css')) {
        content = content.replace(/inset: 120px 40px 140px;/g, 'inset: 200px 40px 140px;');
        content = content.replace(/padding: 220px 80px 300px;/g, 'padding: 260px 80px 300px;');
    }

    writeFileSync(path, content, 'utf8');
    console.log(`Cleaned: ${path}`);
}

clean(composerPath);
clean(stylesPath);
