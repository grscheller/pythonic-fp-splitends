# Makefile for Sphinx documentation
#
#   uv run make devel   build docs for the working tree -> devel/
#   make curr_release   build docs for the current PyPI release -> build/curr_release/
#   make prev_release   build docs for the previous PyPI release -> build/prev_release/
#
# Only build/ is deployed to GitHub Pages.
#
# The release targets document whatever version of the package is installed
# in the active environment (CI installs it from PyPI), using the docs/source
# tree from the release's git tag vX.Y.Z with this commit's conf.py, _static
# and _templates laid over it. Tags made before docs/source existed fall back
# to this commit's docs/source. A missing tag is an error.
#
# Update both versions in the release commit, the one that gets tagged.

PROJECT_NAME = Splitends
PYPI_NAME = splitends
CURR_RELEASE_VERSION = 6.0.0
PREV_RELEASE_VERSION = 3.1.0

SPHINXOPTS ?=
SPHINXBUILD ?= sphinx-build

# source/conf.py reads these from the environment
export PROJECT_NAME PYPI_NAME DOCS_TYPE

help:
	@echo 'To build docs: uv run make {devel | curr_release | prev_release}'

devel:        DOCS_TYPE = devel
devel:        OUTDIR    = devel
devel:        SRCDIR    = source
curr_release: DOCS_TYPE = curr_release
curr_release: OUTDIR    = build/curr_release
curr_release: TAG       = v$(CURR_RELEASE_VERSION)
prev_release: DOCS_TYPE = prev_release
prev_release: OUTDIR    = build/prev_release
prev_release: TAG       = v$(PREV_RELEASE_VERSION)
curr_release prev_release: SRCDIR = tag-src/$(DOCS_TYPE)

# The published builds also need the landing page
curr_release prev_release: build/index.html

devel curr_release prev_release:
	@command -v $(SPHINXBUILD) >/dev/null 2>&1 || { \
	    echo 'Error: $(SPHINXBUILD) not found.'; echo; \
	    $(MAKE) --no-print-directory help; exit 1; }
	@$(if $(TAG),$(call tag_source,$(TAG),$(SRCDIR)))
	@rm -rf '$(OUTDIR)'
	@$(SPHINXBUILD) -b html '$(SRCDIR)' '$(OUTDIR)' $(SPHINXOPTS)

# $(call tag_source,TAG,DIR): docs/source as of TAG, current conf.py on top
define tag_source
git rev-parse -q --verify 'refs/tags/$(1)^{commit}' >/dev/null || { \
    echo 'Error: git tag $(1) not found, every PyPI release needs one.'; exit 1; }; \
rm -rf '$(2)' && mkdir -p '$(2)'; \
if git cat-file -e '$(1):docs/source' 2>/dev/null; then \
    git -C "$$(git rev-parse --show-toplevel)" archive '$(1):docs/source' | tar -x -C '$(2)'; \
else \
    echo 'Note: $(1) has no docs/source, using the current one.'; \
    cp -R source/. '$(2)'; \
fi; \
rm -rf '$(2)/_static' '$(2)/_templates'; \
cp -R source/conf.py source/_static source/_templates '$(2)/'
endef

build/index.html: index.html.in Makefile
	@mkdir -p build
	@sed -e 's/@CURR_RELEASE@/$(CURR_RELEASE_VERSION)/g' \
	     -e 's/@PREV_RELEASE@/$(PREV_RELEASE_VERSION)/g' \
	     -e 's/@PROJECTNAME@/$(PROJECT_NAME)/g' \
	     -e 's/@PYPINAME@/$(PYPI_NAME)/g' \
	     $< > $@

clean:
	@rm -rf build devel tag-src
	@echo Removed all doc build artifacts.

# Expose Makefile variables to scripts: make print-CURR_RELEASE_VERSION
print-%:
	@echo $($*)

.PHONY: help clean devel curr_release prev_release
