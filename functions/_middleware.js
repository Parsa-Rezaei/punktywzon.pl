// Jeden adres kanoniczny: https://punktywzon.pl (bez www). Przekierowanie 301 dla www.punktywzon.pl.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (url.hostname === 'www.punktywzon.pl') {
    url.hostname = 'punktywzon.pl';
    url.protocol = 'https:';
    return Response.redirect(url.toString(), 301);
  }
  return context.next();
}
