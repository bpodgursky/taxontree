### Taxon Tree ###

This is a simple visualization of the taxonomic tree of all known species, using the database provided by the [Catalog of Life](http://www.catalogueoflife.org/).  The site is hosted here:

https://taxontree.bpodgursky.com/

![screenshot](http://i.imgur.com/YIi79DM.png)

Many rough edges; fixes / PRs welcome.

It is a static site. To run it locally (Python 3 is all you need):

    python3 data/build_tree.py            # writes www/tree/, about 5 seconds
    python3 -m http.server -d www

- `data/sources/` holds the parts of the 2015 Annual Checklist the page uses, as tab separated text: every taxon, common names, and source databases.
- `data/check_tree.py` checks that every taxon can be reached and matches the sources.
- `deploy/deploy.sh` builds, checks and uploads the site to S3 and CloudFront.
