class DemoTool < Formula
  desc "Demo CLI"
  homepage "https://example.com/demo"
  url "https://files.pythonhosted.org/packages/source/d/demo-tool/demo_tool-1.2.3.tar.gz"
  sha256 "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  license "MIT"

  depends_on "python@3.12"

  def install
    venv = libexec/"venv"
    system "python3.12", "-m", "venv", venv
    (buildpath/"requirements.txt").write <<~'REQ'
      annotated-types==0.7.0 --hash=sha256:1111111111111111111111111111111111111111111111111111111111111111 --hash=sha256:2222222222222222222222222222222222222222222222222222222222222222
      click==8.2.1 ; sys_platform != 'win32' --hash=sha256:3333333333333333333333333333333333333333333333333333333333333333
    REQ
    system venv/"bin/python", "-m", "pip", "install", "--require-hashes", "--no-deps",
           "-r", buildpath/"requirements.txt"
    system venv/"bin/python", "-m", "pip", "install", "--no-deps", buildpath
    bin.install_symlink venv/"bin/demo"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/demo --version")
  end
end
